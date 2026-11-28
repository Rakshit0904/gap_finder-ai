import uuid

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.schemas.subject import SubjectCreate, SubjectResponse, SubjectUpdate
from app.services.auth import AuthError, AuthService
from app.services.subject import SubjectError, SubjectService

router = APIRouter(prefix="/subjects", tags=["subjects"])


async def _current_user_id(
    db: AsyncSession = Depends(get_db),
    access_token: str | None = Cookie(default=None, alias=settings.ACCESS_COOKIE_NAME),
) -> uuid.UUID:
    auth_service = AuthService(db)
    try:
        user = await auth_service.get_current_user(access_token)
    except AuthError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return user.id


@router.post("", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
async def create_subject(
    payload: SubjectCreate,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> SubjectResponse:
    service = SubjectService(db)
    try:
        subject = await service.create_subject(user_id, payload)
    except SubjectError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return SubjectResponse.model_validate(subject)


@router.get("", response_model=list[SubjectResponse])
async def list_subjects(
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> list[SubjectResponse]:
    service = SubjectService(db)
    subjects = await service.list_subjects(user_id)
    return [SubjectResponse.model_validate(item) for item in subjects]


@router.patch("/{subject_id}", response_model=SubjectResponse)
async def update_subject(
    subject_id: uuid.UUID,
    payload: SubjectUpdate,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> SubjectResponse:
    service = SubjectService(db)
    try:
        subject = await service.update_subject(user_id, subject_id, payload)
    except SubjectError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return SubjectResponse.model_validate(subject)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_subject(
    subject_id: uuid.UUID,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = SubjectService(db)
    try:
        await service.delete_subject(user_id, subject_id)
    except SubjectError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)