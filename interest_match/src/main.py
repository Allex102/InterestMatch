from fastapi import FastAPI

from interest_match.src.presentation.routers.user import router as user_router
from interest_match.src.domain.exceptions import CoreException
from interest_match.src.presentation.handlers.exceptions import exception_handler

app = FastAPI(
    title="Interest Match",
    version="0.0.1",
    description=(
        "API for matching users by interests. "
        "Authentication via JWT tokens (Bearer token in header)."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(
    user_router,
    prefix="/api",
    tags=["entities"],
)

app.add_exception_handler(CoreException, exception_handler)
