from fastapi import APIRouter

from interest_match.src.presentation.api.user.user import router as user

router = APIRouter()

router.include_router(user, prefix="/entities", tags=["entities"])
