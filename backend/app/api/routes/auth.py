from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import clear_auth_cookies, set_auth_cookies
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AuthActionResponse,
    SendOTPRequest,
    SendOTPResponse,
    UserPublicResponse,
    VerifyOTPRequest,
)
from app.services.auth import AuthError, AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/send-otp", response_model=SendOTPResponse)
async def send_otp(
    payload: SendOTPRequest,
    db: AsyncSession = Depends(get_db),
) -> SendOTPResponse:
    service = AuthService(db)
    try:
        expires_in, resend_after = await service.send_otp(payload.email)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    return SendOTPResponse(
        message="OTP sent successfully",
        expires_in=expires_in,
        resend_after=resend_after,
    )


@router.post("/verify-otp", response_model=AuthActionResponse)
async def verify_otp(
    payload: VerifyOTPRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
) -> AuthActionResponse:
    service = AuthService(db)
    try:
        user, access_token, refresh_token = await service.verify_otp(payload.email, payload.otp)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    set_auth_cookies(response, access_token, refresh_token)
    return AuthActionResponse(
        message="Authenticated successfully",
        user=UserPublicResponse.model_validate(user),
    )

@router.get("/me", response_model=UserPublicResponse)
async def get_me(
    db: AsyncSession = Depends(get_db),
    access_token: str | None = Cookie(default=None, alias=settings.ACCESS_COOKIE_NAME),
) -> UserPublicResponse:
    service = AuthService(db)
    try:
        user = await service.get_current_user(access_token)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    return UserPublicResponse.model_validate(user)

@router.post("/refresh", response_model=AuthActionResponse)
async def refresh_session(
    response: Response,
    db: AsyncSession = Depends(get_db),
    refresh_token: str | None = Cookie(default=None, alias=settings.REFRESH_COOKIE_NAME),
) -> AuthActionResponse:
    service = AuthService(db)
    try:
        user, new_access, new_refresh = await service.refresh_tokens(refresh_token)
    except AuthError as exc:
        clear_auth_cookies(response)
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc

    set_auth_cookies(response, new_access, new_refresh)
    return AuthActionResponse(
        message="Session refreshed",
        user=UserPublicResponse.model_validate(user),
    )


@router.post("/logout", response_model=AuthActionResponse, status_code=status.HTTP_200_OK)
async def logout(response: Response) -> AuthActionResponse:
    clear_auth_cookies(response)
    return AuthActionResponse(message="Logged out successfully", user=None)