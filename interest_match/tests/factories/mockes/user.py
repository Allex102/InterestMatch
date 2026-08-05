from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

from interest_match.src.application.interfaces.repositories.user.user import (
    UserRepository,
)
from interest_match.src.application.interfaces.repositories.user.session import (
    UserSessionRepository,
)
from interest_match.src.application.interfaces.repositories.location.city import (
    CityRepository,
)
from interest_match.src.application.interfaces.repositories.location.country import (
    CountryRepository,
)
from interest_match.src.application.interfaces.services.token import (
    TokenInterface,
    TokenPayload,
)
from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)

from interest_match.src.domain.value_objects.user import TokenType


class UserRepositoryMockFactory:
    @staticmethod
    def create(**overrides) -> MagicMock:
        repo = MagicMock(spec=UserRepository)
        repo.get_by_id = AsyncMock(return_value=None)
        repo.get_by_email_or_phone = AsyncMock(return_value=None)
        repo.exists_by_email = AsyncMock(return_value=False)
        repo.exists_by_phone_number = AsyncMock(return_value=False)

        repo.get_users_by_active_status = AsyncMock(return_value=[])

        repo.create = AsyncMock(side_effect=lambda user: user)

        repo.update = AsyncMock(side_effect=lambda user: user)

        repo.deactivate = AsyncMock(return_value=None)

        for key, value in overrides.items():
            setattr(repo, key, value)

        return repo


class UserSessionRepositoryMockFactory:
    @staticmethod
    def create(
        **overrides,
    ) -> MagicMock:

        repo = MagicMock(spec=UserSessionRepository)

        repo.create = AsyncMock()

        repo.get_by_jti = AsyncMock(return_value=None)

        repo.get_by_user_id = AsyncMock(return_value=[])

        repo.revoke = AsyncMock(return_value=True)

        repo.delete_expired = AsyncMock(return_value=0)

        repo.delete_all_user_sessions = AsyncMock(return_value=True)

        for key, value in overrides.items():
            setattr(repo, key, value)

        return repo


class CountryRepositoryMockFactory:
    @staticmethod
    def create(
        **overrides,
    ) -> MagicMock:

        repo = MagicMock(spec=CountryRepository)

        repo.get_by_id = AsyncMock(return_value=None)

        repo.get_countries_by_active_status = AsyncMock(return_value=[])

        repo.create = AsyncMock()

        repo.update = AsyncMock()

        repo.deactivate = AsyncMock(return_value=True)

        for key, value in overrides.items():
            setattr(repo, key, value)

        return repo


class CityRepositoryMockFactory:
    @staticmethod
    def create(
        **overrides,
    ) -> MagicMock:

        repo = MagicMock(spec=CityRepository)

        repo.get_by_id = AsyncMock(return_value=None)

        repo.get_city_exist_by_id = AsyncMock(return_value=False)

        repo.get_cities_by_active_status = AsyncMock(return_value=[])

        repo.get_by_country = AsyncMock(return_value=[])

        repo.search = AsyncMock(return_value=[])

        repo.create = AsyncMock()

        repo.update = AsyncMock()

        repo.deactivate = AsyncMock(return_value=True)

        for key, value in overrides.items():
            setattr(repo, key, value)

        return repo


class PasswordHasherMockFactory:
    @staticmethod
    def create(
        **overrides,
    ) -> MagicMock:

        service = MagicMock(spec=PasswordHasherInterface)

        service.hash = AsyncMock(return_value="hashed_password")

        service.verify = AsyncMock(return_value=True)

        service.validate_strength = MagicMock(return_value=[])

        for key, value in overrides.items():
            setattr(service, key, value)

        return service


class TokenServiceMockFactory:
    @staticmethod
    def create(
        user_id=None,
        **overrides,
    ) -> MagicMock:
        service = MagicMock(spec=TokenInterface)

        access_payload = TokenPayload(
            sub=user_id,
            jti="access-jti",
            exp=9999999999,
            type=TokenType.access,
        )

        refresh_payload = TokenPayload(
            sub=user_id,
            jti="refresh-jti",
            exp=9999999999,
            type=TokenType.refresh,
        )

        service.create_access_token = MagicMock(return_value=access_payload)
        service.create_refresh_token = MagicMock(return_value=refresh_payload)

        service.encode = MagicMock(side_effect=lambda payload: f"jwt.{payload.jti}")

        service.decode = MagicMock()

        for key, value in overrides.items():
            setattr(service, key, value)
        return service
