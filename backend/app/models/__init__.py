# app/models/__init__.py
from app.models.analysis import Analysis
from app.models.assessment import Assessment
from app.models.document import Document
from app.models.email_otp import EmailOTPCode
from app.models.map import KnowledgeMap
from app.models.question import Question
from app.models.revision import Revision
from app.models.subject import Subject
from app.models.topic import Topic
from app.models.user import User

__all__ = [
    "User",
    "EmailOTPCode",
    "Subject",
    "Document",
    "Topic",
    "Question",
    "Assessment",
    "Analysis",
    "KnowledgeMap",
    "Revision",
]