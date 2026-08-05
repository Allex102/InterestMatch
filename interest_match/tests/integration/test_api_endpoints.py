"""Integration tests for entities API endpoints using mocked dependencies."""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from interest_match.src.main import app
from interest_match.src.application.use_cases.user.login import LoginUseCase
from interest_match.src.application.use_cases.user.logout import LogoutUseCase
from interest_match.src.application.use_cases.user.get import GetProfileUseCase
from interest_match.src.application.use_cases.user.update import UpdateProfileUseCase
from interest_match.src.application.use_cases.user.deactivate import (
    DeactivateUserUseCase,
)
from interest_match.src.application.use_cases.user.register import RegisterUserUseCase
from interest_match.src.application.exceptions import LoginException
from interest_match.src.application.interfaces.services import TokenInterface
from interest_match.src.presentation.dependencies.user.user import (
    get_current_user,
    get_uow,
    get_token_service,
    get_password_hasher,
    get_age_service,
)
from interest_match.tests.factories.entities import (
    UserFactory,
    CountryFactory,
)
from interest_match.tests.factories.uow import UnitOfWorkFactory
from interest_match.tests.factories.mockes import (
    PasswordHasherMockFactory,
)

# ===================================================================
# Fixtures
# ===================================================================


@pytest.fixture
def mock_uow(mock_user):
    uow = UnitOfWorkFactory.create()
    uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)
    uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)
    uow.user_repo.exists_by_email = AsyncMock(return_value=False)
    uow.user_repo.exists_by_phone_number = AsyncMock(return_value=False)
    uow.user_repo.update = AsyncMock(return_value=mock_user)
    uow.user_repo.deactivate = AsyncMock(return_value=mock_user)
    uow.session_repo.create = AsyncMock()
    uow.session_repo.get_by_jti = AsyncMock(
        return_value=MagicMock(
            user_id=mock_user.id,
            revoked_at=None,
        )
    )
    uow.session_repo.revoke = AsyncMock(return_value=True)
    uow.country_repo.get_by_id = AsyncMock(return_value=CountryFactory.create())
    uow.city_repo.get_by_id = AsyncMock(
        return_value=MagicMock(id=mock_user.city_id, country_id=mock_user.country_id)
    )
    return uow


@pytest.fixture
def mock_password_hasher():
    return PasswordHasherMockFactory.create()


@pytest.fixture
def access_token(token_service: TokenInterface, mock_user: UserFactory) -> str:
    payload = token_service.create_access_token(mock_user.id)
    return token_service.encode(payload)


@pytest.fixture
def refresh_token(token_service: TokenInterface, mock_user: UserFactory) -> str:
    payload = token_service.create_refresh_token(mock_user.id)
    return token_service.encode(payload)


# ===================================================================
# Helpers
# ===================================================================


def _override_dependencies(mock_uow, mock_password_hasher, token_service):
    """Set up all dependency overrides for a use-case test."""
    app.dependency_overrides.clear()
    app.dependency_overrides[LoginUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[LogoutUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[GetProfileUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[UpdateProfileUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[DeactivateUserUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[RegisterUserUseCase.__init__] = lambda self, **kw: None
    app.dependency_overrides[get_uow] = lambda: mock_uow
    app.dependency_overrides[get_token_service] = lambda: token_service
    app.dependency_overrides[get_password_hasher] = lambda: mock_password_hasher
    app.dependency_overrides[get_age_service] = lambda: MagicMock()


def _mock_get_current_user(mock_user):
    """Override get_current_user to return mock_user instead of hitting DB."""

    async def _get_current_user():
        return mock_user

    app.dependency_overrides[get_current_user] = _get_current_user


def _clear_dependency_overrides():
    """Clear all dependency overrides to prevent leakage between tests."""
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture(autouse=True)
def _cleanup_overrides():
    """Automatically clear dependency overrides after each test."""
    yield
    app.dependency_overrides.clear()


# ===================================================================
# Tests
# ===================================================================


class TestLoginEndpoint:
    @pytest.mark.asyncio
    async def test_login_success(
        self,
        client,
        mock_uow,
        mock_password_hasher,
        token_service: TokenInterface,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)

        mock_login_uc = MagicMock()

        def mock_login_init(self, **kw):
            self.execute = mock_login_uc.execute

        mock_login_uc.execute = AsyncMock()

        from interest_match.src.application.dto.user import LoginResponseDTO

        mock_login_uc.execute.return_value = LoginResponseDTO(
            access_token="jwt.access-jti",
            refresh_token="jwt.refresh-jti",
        )

        with patch.object(LoginUseCase, "__init__", mock_login_init):
            resp = await client.post(
                "/api/entities/login",
                json={"login": "test@example.com", "password": "secret"},
            )

        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    @pytest.mark.asyncio
    async def test_login_bad_credentials(
        self,
        client,
        mock_uow,
        mock_password_hasher,
        token_service: TokenInterface,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)

        mock_login_uc = MagicMock()

        def mock_login_init(self, **kw):
            self.execute = mock_login_uc.execute

        mock_login_uc.execute = AsyncMock(
            side_effect=LoginException("Invalid credentials")
        )

        with patch.object(LoginUseCase, "__init__", mock_login_init):
            resp = await client.post(
                "/api/entities/login",
                json={"login": "test@example.com", "password": "wrong"},
            )

        assert resp.status_code == 401


class TestLogoutEndpoint:
    @pytest.mark.asyncio
    async def test_logout_success(
        self,
        client,
        mock_user,
        token_service: TokenInterface,
        mock_uow,
        mock_password_hasher,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)
        _mock_get_current_user(mock_user)

        payload = token_service.create_refresh_token(mock_user.id)
        token = token_service.encode(payload)

        mock_logout_uc = MagicMock()

        def mock_logout_init(self, **kw):
            self.execute = mock_logout_uc.execute

        mock_logout_uc.execute = AsyncMock()

        with patch.object(LogoutUseCase, "__init__", mock_logout_init):
            resp = await client.post(
                "/api/entities/logout",
                json={"refresh_token": token},
                headers={"Authorization": f"Bearer {token_service.encode(payload)}"},
            )

        assert resp.status_code == 204

    @pytest.mark.asyncio
    async def test_logout_no_token(self, client):
        resp = await client.post(
            "/api/entities/logout",
            json={"refresh_token": "token"},
        )
        assert resp.status_code in (401, 403, 422)


class TestGetProfileEndpoint:
    @pytest.mark.asyncio
    async def test_get_profile_success(
        self,
        client,
        mock_user,
        token_service,
        mock_uow,
        mock_password_hasher,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)
        _mock_get_current_user(mock_user)

        access_tok = token_service.encode(
            token_service.create_access_token(mock_user.id)
        )

        mock_get_uc = MagicMock()

        def mock_get_init(self, **kw):
            self.execute = mock_get_uc.execute

        now = datetime.now(tz=timezone.utc)
        mock_get_uc.execute = AsyncMock(
            return_value=MagicMock(
                id=mock_user.id,
                first_name=mock_user.first_name,
                last_name=mock_user.last_name,
                middle_name=mock_user.middle_name,
                email=mock_user.email,
                phone_number=mock_user.phone_number,
                country_name="Country",
                city_name="City",
                date_of_birth=mock_user.date_of_birth,
                user_type=mock_user.user_type,
                verification_status=mock_user.verification_status,
                gender=mock_user.gender,
                is_active=True,
                note=None,
                last_activity=None,
                created_at=now,
                updated_at=now,
            )
        )

        with patch.object(GetProfileUseCase, "__init__", mock_get_init):
            resp = await client.get(
                "/api/entities/profile",
                headers={"Authorization": f"Bearer {access_tok}"},
            )

        assert resp.status_code == 200
        data = resp.json()
        assert data["email"] == mock_user.email

    @pytest.mark.asyncio
    async def test_get_profile_no_token(self, client):
        resp = await client.get("/api/entities/profile")
        assert resp.status_code in (401, 403)


class TestUpdateProfileEndpoint:
    @pytest.mark.asyncio
    async def test_update_profile_success(
        self,
        client,
        mock_user,
        token_service,
        mock_uow,
        mock_password_hasher,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)
        _mock_get_current_user(mock_user)

        access_tok = token_service.encode(
            token_service.create_access_token(mock_user.id)
        )

        mock_update_uc = MagicMock()

        def mock_update_init(self, **kw):
            self.execute = mock_update_uc.execute

        now = datetime.now(tz=timezone.utc)
        mock_update_uc.execute = AsyncMock(
            return_value=MagicMock(
                id=mock_user.id,
                first_name="UpdatedName",
                last_name=mock_user.last_name,
                middle_name=mock_user.middle_name,
                email=mock_user.email,
                phone_number=mock_user.phone_number,
                country_name="Country",
                city_name="City",
                date_of_birth=mock_user.date_of_birth,
                user_type=mock_user.user_type,
                verification_status=mock_user.verification_status,
                gender=mock_user.gender,
                is_active=True,
                last_activity=None,
                created_at=now,
                updated_at=now,
            )
        )

        with patch.object(UpdateProfileUseCase, "__init__", mock_update_init):
            resp = await client.patch(
                "/api/entities/profile",
                json={"first_name": "UpdatedName"},
                headers={"Authorization": f"Bearer {access_tok}"},
            )

        assert resp.status_code == 200
        data = resp.json()
        assert data["first_name"] == "UpdatedName"


class TestDeactivateProfileEndpoint:
    @pytest.mark.asyncio
    async def test_deactivate_profile_success(
        self,
        client,
        mock_user,
        token_service,
        mock_uow,
        mock_password_hasher,
    ):
        _override_dependencies(mock_uow, mock_password_hasher, token_service)
        _mock_get_current_user(mock_user)

        access_tok = token_service.encode(
            token_service.create_access_token(mock_user.id)
        )

        mock_deact_uc = MagicMock()

        def mock_deact_init(self, **kw):
            self.execute = mock_deact_uc.execute

        mock_deact_uc.execute = AsyncMock()

        with patch.object(DeactivateUserUseCase, "__init__", mock_deact_init):
            resp = await client.post(
                "/api/entities/deactivate",
                headers={"Authorization": f"Bearer {access_tok}"},
            )

        assert resp.status_code == 204
