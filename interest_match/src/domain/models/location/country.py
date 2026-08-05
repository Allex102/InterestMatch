import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from interest_match.src.domain.models.base import Base

if TYPE_CHECKING:
    from interest_match.src.domain.models.user import User
    from interest_match.src.domain.models.location import City


class Country(Base):
    __tablename__ = "country"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="country name",
        unique=True,
    )
    phone_code_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("phone_code.id"),
        nullable=False,
        comment="country phone_code_id",
    )
    phone_code: Mapped["PhoneCode"] = relationship(
        back_populates="country", uselist=False
    )
    is_active: Mapped[bool] = mapped_column(
        default=True, nullable=False, comment="country is active"
    )
    users: Mapped[list[User]] = relationship(back_populates="country")
    city: Mapped[list[City]] = relationship(back_populates="country")


class PhoneCode(Base):
    __tablename__ = "phone_code"

    code: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        comment="international phone code",
        unique=True,
    )
    country: Mapped[Country] = relationship(back_populates="phone_code", uselist=False)
    is_active: Mapped[bool] = mapped_column(
        default=True, comment="phone code is active", nullable=False
    )
