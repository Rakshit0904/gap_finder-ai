from io import BytesIO
from pathlib import Path
import uuid

from docx import Document as DocxDocument
from fastapi import UploadFile
from pydantic import BaseModel, Field
from pypdf import PdfReader
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.subject import Subject

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx"}
UPLOAD_DIR = Path("uploads")


class DocumentType:
    SYLLABUS = "syllabus"
    NOTES = "notes"
    TEXTBOOK = "textbook"
    EXAM = "exam"
    OTHER = "other"

class DocumentStatus:
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentUploadInput(BaseModel):
    document_type: str = Field(default=DocumentType.OTHER, min_length=1, max_length=50)


class DocumentError(Exception):
    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(detail)


class DocumentService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def _verify_subject_owner(self, user_id: uuid.UUID, subject_id: uuid.UUID) -> Subject:
        result = await self.db.execute(
            select(Subject).where(
                Subject.id == subject_id,
                Subject.user_id == user_id,
            )
        )
        subject = result.scalar_one_or_none()
        if subject is None:
            raise DocumentError(status_code=404, detail="Subject not found.")
        return subject

    @staticmethod
    def _extract_text(raw_bytes: bytes, ext: str) -> tuple[str, int | None]:
        if ext == ".txt":
            return raw_bytes.decode("utf-8", errors="ignore").strip(), None

        if ext == ".pdf":
            reader = PdfReader(BytesIO(raw_bytes))
            pages = [(page.extract_text() or "").strip() for page in reader.pages]
            return "\n\n".join(p for p in pages if p).strip(), len(reader.pages)

        if ext == ".docx":
            doc = DocxDocument(BytesIO(raw_bytes))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text and p.text.strip()]
            return "\n\n".join(paragraphs).strip(), None

        raise DocumentError(status_code=400, detail="Unsupported file type. Use .txt, .pdf, or .docx.")

    async def create_document(
        self,
        user_id: uuid.UUID,
        subject_id: uuid.UUID,
        file: UploadFile,
        doc_type: str = DocumentType.OTHER,
    ) -> Document:
        await self._verify_subject_owner(user_id, subject_id)

        parsed = DocumentUploadInput(document_type=doc_type.strip().lower())
        file_path = Path(Path(file.filename or "").name)
        ext = file_path.suffix.lower()

        if ext not in ALLOWED_EXTENSIONS:
            raise DocumentError(
                status_code=400,
                detail="Only .txt, .pdf, and .docx files are allowed.",
            )

        raw_bytes = await file.read()
        if not raw_bytes:
            raise DocumentError(status_code=400, detail="Uploaded file is empty.")

        extracted_text, page_count = self._extract_text(raw_bytes, ext)
        if not extracted_text:
            raise DocumentError(
                status_code=400,
                detail="Could not extract readable text from the file.",
            )

        doc_id = uuid.uuid4()
        target_dir = UPLOAD_DIR / str(user_id) / str(subject_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        stored_file = target_dir / f"{doc_id}{ext}"
        stored_file.write_bytes(raw_bytes)

        document = Document(
            id=doc_id,
            user_id=user_id,
            subject_id=subject_id,
            title=file_path.stem or file_path.name,
            file_name=file_path.name,
            file_path=str(stored_file),
            file_size_bytes=len(raw_bytes),
            mime_type=file.content_type or "application/octet-stream",
            document_type=parsed.document_type,
            status=DocumentStatus.COMPLETED,
            page_count=page_count,
            chunk_count=0,
        )
        self.db.add(document)
        await self.db.commit()
        await self.db.refresh(document)
        return document