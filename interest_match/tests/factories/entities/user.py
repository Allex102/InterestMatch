from __future__ import annotations

import uuid
from datetime import date, datetime, timezone

from interest_match.src.domain.models.user.user import User
from interest_match.src.domain.models.user.session import UserSession
from interest_match.src.domain.models.location.country import Country
from interest_match.src.domain.models.location.city import City

from interest_match.src.domain.value_objects.user import (
    Gender,
    UserType,
    VerificationStatus,
)


class UUIDFactory:
    USER_ID = uuid.UUID("550e8400-e29b-41d4-a716-446655440000")
    COUNTRY_ID = uuid.UUID("660e8400-e29b-41d4-a716-446655440001")
    CITY_ID = uuid.UUID("770e8400-e29b-41d4-a716-446655440002")
    SESSION_ID = uuid.UUID("880e8400-e29b-41d4-a716-446655440003")


class UserFactory:
    @classmethod
    def create(cls, **overrides) -> User:
        data = {
            "id": UUIDFactory.USER_ID,
            "first_name": "Test",
            "last_name": "User",
            "middle_name": "Middle",
            "email": "test@example.com",
            "phone_number": "+71234567890",
            "password_hash": "hashed_password",
            "gender": Gender.male,
            "date_of_birth": date(
                1990,
                1,
                1,
            ),
            "user_type": UserType.user,
            "verification_status": VerificationStatus.verified,
            "is_active": True,
            "country_id": UUIDFactory.COUNTRY_ID,
            "city_id": UUIDFactory.CITY_ID,
            "note": None,
            "last_activity": None,
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }

        data.update(overrides)
        return User(**data)


class UserSessionFactory:
    @classmethod
    def create(cls, **overrides) -> UserSession:
        data = {
            "id": UUIDFactory.SESSION_ID,
            "user_id": UUIDFactory.USER_ID,
            "jti": "refresh-jti",
            "refresh_token_hash": "hashed_refresh_token",
            "device_name": "Test Device",
            "revoked_at": None,
            "expires_at": datetime.now(timezone.utc),
            "created_at": datetime.now(timezone.utc),
            "updated_at": None,
        }

        data.update(overrides)
        return UserSession(**data)


class CountryFactory:
    @classmethod
    def create(
        cls,
        **overrides,
    ) -> Country:
        data = {
            "id": UUIDFactory.COUNTRY_ID,
            "name": "Test Country",
            "is_active": True,
        }

        data.update(overrides)
        return Country(**data)


class CityFactory:
    @classmethod
    def create(cls, **overrides) -> City:
        data = {
            "id": UUIDFactory.CITY_ID,
            "name": "Test City",
            "country_id": UUIDFactory.COUNTRY_ID,
            "is_active": True,
        }

        data.update(overrides)
        return City(**data)
