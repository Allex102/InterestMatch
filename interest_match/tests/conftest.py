from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from interest_match.src.main import app

from interest_match.src.application.interfaces.services.token import TokenInterface
from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)
from interest_match.src.config.base import JWTSettings

from interest_match.src.domain.value_objects.user import Gender

from interest_match.src.infrastructure.services.token import TokenService
from interest_match.src.infrastructure.services.password import PasswordService

from interest_match.src.presentation.dependencies.user.user import (
    get_uow,
    get_password_hasher,
    get_token_service,
)

from interest_match.tests.factories.entities import UserFactory
from interest_match.tests.factories.uow import UnitOfWorkFactory

test_jwt_settings = JWTSettings(
    JWT_SECRET_KEY="test_secret_key_for_testing_only",
    JWT_ALGORITHM="HS256",
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30,
    JWT_REFRESH_TOKEN_EXPIRE_DAYS=7,
)


@pytest.fixture
def jwt_settings() -> JWTSettings:
    return test_jwt_settings


@pytest.fixture
def token_service(
    jwt_settings: JWTSettings,
) -> TokenInterface:
    return TokenService(jwt_settings)


@pytest.fixture
def password_hasher() -> PasswordHasherInterface:
    return PasswordService()


@pytest.fixture
def mock_uow() -> UnitOfWorkFactory:
    return UnitOfWorkFactory.create()


@pytest.fixture
def mock_user() -> UserFactory:
    return UserFactory.create()


@pytest.fixture
def inactive_user() -> UserFactory:
    return UserFactory.create(
        email="inactive@example.com",
        phone_number="+79876543210",
        first_name="Inactive",
        gender=Gender.female,
        date_of_birth="1995-05-15",
        is_active=False,
    )


@pytest.fixture
def access_token(
    token_service: TokenInterface,
    mock_user: UserFactory,
) -> str:
    payload = token_service.create_access_token(mock_user.id)

    return token_service.encode(payload)


@pytest.fixture
def refresh_token(
    token_service: TokenInterface,
    mock_user: UserFactory,
) -> str:
    payload = token_service.create_refresh_token(mock_user.id)

    return token_service.encode(payload)


@pytest.fixture
def override_dependencies(
    mock_uow,
    password_hasher,
    token_service,
):
    async def override_uow():
        return mock_uow

    async def override_password():
        return password_hasher

    async def override_token():
        return token_service

    app.dependency_overrides[get_uow] = override_uow
    app.dependency_overrides[get_password_hasher] = override_password
    app.dependency_overrides[get_token_service] = override_token

    yield

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def async_client(
    override_dependencies,
) -> AsyncGenerator[AsyncClient, None]:

    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client
