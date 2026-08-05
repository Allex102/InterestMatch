import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import (
    String,
    Enum,
    Date,
    ForeignKey,
    DateTime,
    Boolean,
    Index,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.hybrid import hybrid_property

from interest_match.src.domain.models.base import Base
from interest_match.src.domain.value_objects.user import (
    Gender,
    UserType,
    VerificationStatus,
)

if TYPE_CHECKING:
    from interest_match.src.domain.models.location import Country, City
    from interest_match.src.domain.models.user.session import UserSession


class User(Base):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="entities first name",
    )
    last_name: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="entities last name"
    )
    middle_name: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="entities middle name"
    )
    gender: Mapped[Gender] = mapped_column(
        Enum(Gender, name="gender"), nullable=False, comment="user_gender"
    )
    date_of_birth: Mapped[datetime.date] = mapped_column(
        Date, nullable=False, comment="entities date of birth"
    )
    country_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("country.id"), nullable=False, comment="country id"
    )
    country: Mapped[Country] = relationship(back_populates="users")
    city_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("city.id"), nullable=False, comment="city id"
    )
    city: Mapped[City] = relationship(back_populates="users")
    email: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="entities email", unique=True
    )
    last_activity: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        comment="entities last activity",
        server_default=func.now(),
    )
    phone_number: Mapped[str] = mapped_column(
        String(20), nullable=False, comment="entities phone number", unique=True
    )
    user_type: Mapped[UserType] = mapped_column(
        Enum(UserType, name="user_type"),
        nullable=False,
        default=UserType.user,
        comment="entities type",
    )
    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus, name="verification_status"),
        nullable=False,
        default=VerificationStatus.unverified,
        comment="verification status",
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, comment="is entities active"
    )
    note: Mapped[str | None] = mapped_column(
        String(255), nullable=True, comment="entities note"
    )
    password_hash: Mapped[str] = mapped_column(String(512), nullable=False)
    session: Mapped[list[UserSession]] = relationship(
        back_populates="user", cascade="all, delete-orphan", lazy="selectin"
    )

    @hybrid_property
    def full_name_hybrid(self) -> str:
        """Возвращает полное имя (first_name + last_name)"""
        parts = [self.first_name]

        if self.middle_name:
            parts.append(self.middle_name)

        parts.append(self.last_name)

        return " ".join(parts)

    @full_name_hybrid.expression
    def full_name_hybrid(cls):
        return (
            cls.first_name.op("||")(" ")
            .op("||")(cls.last_name)
            .op("||")(" ")
            .op("||")(func.coalesce(cls.middle_name, ""))
        )

    __table_args__ = (
        Index(
            "ix_user_full_name_trgm",
            text("""
                (
                    first_name ||
                    ' ' ||
                    last_name ||
                    ' ' ||
                    COALESCE(middle_name, '')
                )
                """),
            postgresql_using="gin",
            postgresql_ops={
                """
                (
                    first_name ||
                    ' ' ||
                    last_name ||
                    ' ' ||
                    COALESCE(middle_name, '')
                )
                """: "gin_trgm_ops"
            },
        ),
        Index("ix_user_country_id", "country_id"),
        Index("ix_user_city_id", "city_id"),
        Index("ix_user_date_of_birth", "date_of_birth"),
        Index("ix_user_last_activity", "last_activity"),
        Index("ix_user_is_active", "is_active"),
        Index("ix_user_user_type", "user_type"),
    )
