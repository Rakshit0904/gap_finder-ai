from datetime import datetime, timedelta, timezone
import logging
import uuid

from sqlalchemy import desc, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.email import send_otp_email
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_otp_code,
    hash_otp_code,
    verify_otp_hash,
)
from app.models.email_otp import EmailOTPCode
from app.models.user import User

logger = logging.getLogger(__name__)


class AuthError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class AuthService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    @staticmethod
    def _normalize_email(email: str) -> str:
        return email.strip().lower()

    async def _get_user_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def _get_user_by_email(self, email: str) -> User | None:
        result = await self.db.execute(
            select(User).where(User.email == self._normalize_email(email))
        )
        return result.scalar_one_or_none()

    async def _get_or_create_user(self, email: str) -> User:
        normalized = self._normalize_email(email)
        user = await self._get_user_by_email(normalized)
        if user is None:
            user = User(
                email=normalized,
                full_name=None,
                is_verified=False,
                is_active=True,
            )
            self.db.add(user)
            await self.db.flush()
            await self.db.refresh(user)
        return user

    async def send_otp(self, email: str) -> tuple[int, int]:
        """Generate, store, and email an OTP. Returns (expires_in_seconds, resend_after_seconds)."""
        normalized_email = self._normalize_email(email)
        now = datetime.now(timezone.utc)

        latest_result = await self.db.execute(
            select(EmailOTPCode)
            .where(EmailOTPCode.email == normalized_email)
            .order_by(desc(EmailOTPCode.created_at))
            .limit(1)
        )
        latest = latest_result.scalar_one_or_none()

        if latest is not None:
            elapsed = (now - latest.created_at).total_seconds()
            if elapsed < settings.OTP_RESEND_COOLDOWN_SECONDS:
                retry_after = max(1, int(settings.OTP_RESEND_COOLDOWN_SECONDS - elapsed))
                raise AuthError(
                    status_code=429,
                    detail=f"Please wait {retry_after} seconds before requesting another OTP.",
                )

        user = await self._get_or_create_user(normalized_email)

        await self.db.execute(
            update(EmailOTPCode)
            .where(
                EmailOTPCode.email == normalized_email,
                EmailOTPCode.is_used.is_(False),
                EmailOTPCode.expires_at > now,
            )
            .values(is_used=True, consumed_at=now)
        )

        otp_code = generate_otp_code(settings.OTP_LENGTH)
        code_hash = hash_otp_code(otp_code, normalized_email)

        otp_record = EmailOTPCode(
            user_id=user.id,
            email=normalized_email,
            code_hash=code_hash,
            expires_at=now + timedelta(seconds=settings.OTP_EXPIRE_SECONDS),
            attempts=0,
            max_attempts=settings.OTP_MAX_ATTEMPTS,
            is_used=False,
            consumed_at=None,
        )
        self.db.add(otp_record)
        await self.db.commit()

        await send_otp_email(normalized_email, otp_code, settings.OTP_EXPIRE_SECONDS)

        logger.info(
            "[AUTH OTP] email=%s otp=%s expires_in=%ss",
            normalized_email,
            otp_code,
            settings.OTP_EXPIRE_SECONDS,
        )
        print(f"[DEV OTP] {normalized_email} -> {otp_code}")

        return settings.OTP_EXPIRE_SECONDS, settings.OTP_RESEND_COOLDOWN_SECONDS

    async def verify_otp(self, email: str, otp: str) -> tuple[User, str, str]:
        """Verify OTP, delete the used OTP row, mark user verified, and issue tokens."""
        normalized_email = self._normalize_email(email)
        now = datetime.now(timezone.utc)

        result = await self.db.execute(
            select(EmailOTPCode)
            .where(
                EmailOTPCode.email == normalized_email,
                EmailOTPCode.is_used.is_(False),
                EmailOTPCode.expires_at > now,
            )
            .order_by(desc(EmailOTPCode.created_at))
            .limit(1)
        )
        otp_record = result.scalar_one_or_none()

        if otp_record is None:
            raise AuthError(status_code=400, detail="OTP is invalid or has expired.")

        if otp_record.attempts >= otp_record.max_attempts:
            raise AuthError(status_code=400, detail="Maximum OTP verification attempts exceeded.")

        if not verify_otp_hash(otp.strip(), normalized_email, otp_record.code_hash):
            otp_record.attempts += 1
            if otp_record.attempts >= otp_record.max_attempts:
                otp_record.is_used = True
                otp_record.consumed_at = now
            await self.db.commit()
            raise AuthError(status_code=400, detail="Invalid OTP code.")

        user = await self._get_or_create_user(normalized_email)
        if not user.is_active:
            raise AuthError(status_code=403, detail="User account is inactive.")

        await self.db.delete(otp_record)
        user.is_verified = True
        user.last_login_at = now
        await self.db.commit()
        await self.db.refresh(user)

        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)
        return user, access_token, refresh_token

    async def refresh_tokens(self, refresh_token: str | None) -> tuple[User, str, str]:
        """Validate refresh token cookie and rotate access + refresh tokens."""
        if not refresh_token:
            raise AuthError(status_code=401, detail="Refresh token missing.")

        payload = decode_token(refresh_token, expected_type="refresh")
        if payload is None:
            raise AuthError(status_code=401, detail="Invalid or expired refresh token.")

        try:
            user_id = uuid.UUID(str(payload["sub"]))
        except ValueError as exc:
            raise AuthError(status_code=401, detail="Invalid token subject.") from exc

        user = await self._get_user_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthError(status_code=401, detail="User not found or inactive.")

        new_access = create_access_token(user.id)
        new_refresh = create_refresh_token(user.id)
        return user, new_access, new_refresh

    async def get_current_user(self, access_token: str | None) -> User:
        """Validate access token cookie and return the active authenticated User."""
        if not access_token:
            raise AuthError(status_code=401, detail="Not authenticated.")

        payload = decode_token(access_token, expected_type="access")
        if payload is None:
            raise AuthError(status_code=401, detail="Invalid or expired access token.")

        try:
            user_id = uuid.UUID(str(payload["sub"]))
        except ValueError as exc:
            raise AuthError(status_code=401, detail="Invalid token payload.") from exc

        user = await self._get_user_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthError(status_code=401, detail="User not found or inactive.")

        return user