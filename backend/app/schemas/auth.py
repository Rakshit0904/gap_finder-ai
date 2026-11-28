from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class SendOTPRequest(BaseModel):
    email: EmailStr


class SendOTPResponse(BaseModel):
    message: str = "OTP sent successfully"
    expires_in: int = 300
    resend_after: int = 60


class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=4, max_length=10, pattern=r"^\d+$")


class UserUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, max_length=150)


class UserPublicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str | None = None
    is_verified: bool
    is_active: bool
    last_login_at: datetime | None = None
    created_at: datetime


class AuthActionResponse(BaseModel):
    message: str
    user: UserPublicResponse | None = None


class EmailOTPStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    expires_at: datetime
    attempts: int
    max_attempts: int
    is_used: bool
    consumed_at: datetime | None = None
    created_at: datetime