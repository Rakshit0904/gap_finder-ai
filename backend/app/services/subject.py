from datetime import datetime, timezone
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.subject import Subject
from app.schemas.subject import SubjectCreate, SubjectUpdate


class SubjectError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class SubjectService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _get_owned_subject(self, user_id: uuid.UUID, subject_id: uuid.UUID) -> Subject:
        result = await self.db.execute(
            select(Subject).where(
                Subject.id == subject_id,
                Subject.user_id == user_id,
            )
        )
        subject = result.scalar_one_or_none()
        if subject is None:
            raise SubjectError(status_code=404, detail="Subject not found.")
        return subject

    async def create_subject(self, user_id: uuid.UUID, payload: SubjectCreate) -> Subject:
        subject = Subject(
            user_id=user_id,
            name=payload.name.strip(),
            description=payload.description.strip() if payload.description else None,
            exam_date=payload.exam_date,
        )
        self.db.add(subject)
        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def list_subjects(self, user_id: uuid.UUID) -> list[Subject]:
        result = await self.db.execute(
            select(Subject)
            .where(Subject.user_id == user_id)
            .order_by(Subject.created_at.desc())
        )
        return list(result.scalars().all()) 
    async def update_subject( 
        self,
        user_id: uuid.UUID,
        subject_id: uuid.UUID,
        payload: SubjectUpdate,
    ) -> Subject:
        subject = await self._get_owned_subject(user_id, subject_id)
        updates = payload.model_dump(exclude_unset=True)

        if "name" in updates and updates["name"] is not None:
            subject.name = updates["name"].strip()
        if "description" in updates:
            subject.description = (
                updates["description"].strip() if updates["description"] is not None else None
            )
        if "exam_date" in updates:
            subject.exam_date = updates["exam_date"]

        subject.updated_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(subject)
        return subject

    async def delete_subject(self, user_id: uuid.UUID, subject_id: uuid.UUID) -> None:
        subject = await self._get_owned_subject(user_id, subject_id)
        await self.db.delete(subject)
        await self.db.commit()