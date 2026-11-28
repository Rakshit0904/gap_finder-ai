from fastapi import APIRouter

from app.api.routes.auth import router as auth_router
from app.api.routes.documents import router as documents_router
from app.api.routes.subjects import router as subjects_router

router = APIRouter()
router.include_router(auth_router)
router.include_router(subjects_router)
router.include_router(documents_router)