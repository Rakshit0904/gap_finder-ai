import uuid

from fastapi import APIRouter, Cookie, Depends, File, Form, HTTPException, Response, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.schemas.document import DocumentResponse
from app.services.auth import AuthError, AuthService
from app.services.document import DocumentError, DocumentService

router = APIRouter(tags=["documents"])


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


@router.post(
    "/subjects/{subject_id}/documents",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_document(
    subject_id: uuid.UUID,
    file: UploadFile = File(...),
    doc_type: str = Form(default="notes"),
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    service = DocumentService(db)
    try:
        document = await service.create_document(
            user_id=user_id,
            subject_id=subject_id,
            file=file,
            doc_type=doc_type,
        )
    except DocumentError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return DocumentResponse.model_validate(document)


@router.get("/subjects/{subject_id}/documents", response_model=list[DocumentResponse])
async def list_subject_documents(
    subject_id: uuid.UUID,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> list[DocumentResponse]:
    service = DocumentService(db)
    try:
        documents = await service.list_documents(user_id=user_id, subject_id=subject_id)
    except DocumentError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return [DocumentResponse.model_validate(item) for item in documents]


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: uuid.UUID,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> DocumentResponse:
    service = DocumentService(db)
    try:
        document = await service.get_document(user_id=user_id, document_id=document_id)
    except DocumentError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return DocumentResponse.model_validate(document)


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: uuid.UUID,
    user_id: uuid.UUID = Depends(_current_user_id),
    db: AsyncSession = Depends(get_db),
) -> Response:
    service = DocumentService(db)
    try:
        await service.delete_document(user_id=user_id, document_id=document_id)
    except DocumentError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)