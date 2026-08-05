import uuid
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey, Float, CheckConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates, composite

from interest_match.src.domain.models.base import Base

from interest_match.src.domain.value_objects.location import Timezone, Coordinates

if TYPE_CHECKING:
    from interest_match.src.domain.models.user import User
    from interest_match.src.domain.models.location import Country


class City(Base):
    __tablename__ = "city"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="city name",
    )
    country_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("country.id"), nullable=False, comment="country_id"
    )
    country: Mapped[Country] = relationship(back_populates="city")
    latitude: Mapped[float | None] = mapped_column(
        Float, nullable=True, comment="latitude of city"
    )
    longitude: Mapped[float | None] = mapped_column(
        Float, nullable=True, comment="longitude of city"
    )
    coordinates: Mapped[Coordinates] = composite(
        Coordinates,
        latitude,
        longitude,
    )
    timezone: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="city timezone"
    )
    is_active: Mapped[bool] = mapped_column(
        default=True, nullable=False, comment="city is active"
    )
    users: Mapped[list[User]] = relationship(back_populates="city")

    @validates("latitude", "longitude")
    def validate_coordinates(self, key, value):
        if key == "latitude":
            Coordinates(value, self.longitude)

        if key == "longitude":
            Coordinates(self.latitude, value)

        return value

    @validates("timezone")
    def validate_timezone(self, value: str) -> str:
        Timezone(value)
        return value

    __table_args__ = (
        CheckConstraint(
            """
            (latitude IS NULL AND longitude IS NULL)
            OR
            (latitude BETWEEN -90 AND 90 
             AND longitude BETWEEN -180 AND 180)
            """,
            name="check_city_coordinates",
        ),
        Index("ix_city_country_id", "country_id"),
        Index("ix_city_is_active", "is_active"),
    )
