import asyncio
import logging

import resend

from app.core.config import settings

logger = logging.getLogger(__name__)


def _send_otp_sync(to_email: str, otp_code: str, expires_in_seconds: int) -> None:
    resend.api_key = settings.RESEND_API_KEY
    minutes = max(1, expires_in_seconds // 60)

    resend.Emails.send(
        {
            "from": settings.RESEND_FROM_EMAIL,
            "to": [to_email],
            "subject": "Your GapFinder AI Login OTP",
            "html": (
                f"<p>Your one-time verification code is: <strong>{otp_code}</strong></p>"
                f"<p>This code expires in {minutes} minute(s).</p>"
            ),
        }
    )


async def send_otp_email(to_email: str, otp_code: str, expires_in_seconds: int) -> None:
    if not settings.RESEND_API_KEY:
        logger.warning("RESEND_API_KEY is not set; skipping Resend email to %s", to_email)
        return

    await asyncio.to_thread(_send_otp_sync, to_email, otp_code, expires_in_seconds)