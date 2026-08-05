import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import String, Uuid, ForeignKey, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from interest_match.src.domain.models.base import Base

if TYPE_CHECKING:
    from interest_match.src.domain.models.user.user import User


class UserSession(Base):
    __tablename__ = "user_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id"), nullable=False, comment="entities id"
    )
    jti: Mapped[str] = mapped_column(
        String(36), nullable=False, comment="JWT id", unique=True
    )
    refresh_token_hash: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="refresh token hash"
    )
    device_name: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="device name"
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, comment="revoked at"
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, comment="session expiration time"
    )
    user: Mapped[User] = relationship(back_populates="session")

    __table_args__ = (
        Index("ix_user_sessions_user_id", "user_id"),
        Index("ix_user_sessions_expires_at", "expires_at"),
        Index("ix_user_sessions_revoked_at", "revoked_at"),
    )
