from unittest.mock import AsyncMock

import pytest

from interest_match.src.application.dto.user.request import LoginRequestDTO
from interest_match.src.application.dto.user.response import LoginResponseDTO
from interest_match.src.application.exceptions import LoginException
from interest_match.src.application.use_cases.user.login import LoginUseCase
from interest_match.tests.factories.entities import UserFactory
from interest_match.tests.factories.uow import UnitOfWorkFactory
from interest_match.tests.factories.mockes import (
    PasswordHasherMockFactory,
    TokenServiceMockFactory,
)


@pytest.fixture
def mock_user():
    return UserFactory.create()


@pytest.fixture
def mock_uow():
    return UnitOfWorkFactory.create()


@pytest.fixture
def mock_password_hasher():
    return PasswordHasherMockFactory.create()


@pytest.fixture
def mock_token_service():
    return TokenServiceMockFactory.create()


@pytest.fixture
def login_use_case(mock_uow, mock_password_hasher, mock_token_service):
    return LoginUseCase(
        uow=mock_uow,
        password_hasher=mock_password_hasher,
        token_service=mock_token_service,
    )


class TestLoginUseCase:
    async def test_success_with_email(self, login_use_case, mock_uow, mock_user):
        mock_uow.user_repo.get_by_email = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="test@example.com", password="secret")
        result = await login_use_case.execute(request)

        assert isinstance(result, LoginResponseDTO)
        assert result.access_token == "jwt.access-jti"
        assert result.refresh_token == "jwt.refresh-jti"
        mock_uow.commit.assert_called_once()

    async def test_success_with_phone(self, login_use_case, mock_uow, mock_user):
        mock_uow.user_repo.get_by_phone = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="+71234567890", password="secret")
        result = await login_use_case.execute(request)

        assert result.access_token == "jwt.access-jti"
        assert result.refresh_token == "jwt.refresh-jti"

    async def test_invalid_email_raises_exception(self, login_use_case):
        request = LoginRequestDTO(login="not-an-email-or-phone", password="secret")

        with pytest.raises(
            LoginException, match="Login must be a valid email or phone number"
        ):
            await login_use_case.execute(request)

    async def test_user_not_found_raises_exception(self, login_use_case, mock_uow):
        mock_uow.user_repo.get_by_email = AsyncMock(return_value=None)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=None)

        request = LoginRequestDTO(login="test@example.com", password="secret")

        with pytest.raises(LoginException, match="Invalid credentials"):
            await login_use_case.execute(request)

    async def test_wrong_password_raises_exception(
        self, login_use_case, mock_uow, mock_user
    ):
        mock_password_hasher = PasswordHasherMockFactory.create()
        mock_password_hasher.verify = AsyncMock(return_value=False)

        use_case = LoginUseCase(
            uow=mock_uow,
            password_hasher=mock_password_hasher,
            token_service=TokenServiceMockFactory.create(),
        )
        use_case.uow.user_repo.get_by_email = AsyncMock(return_value=mock_user)
        use_case.uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="test@example.com", password="wrong")

        with pytest.raises(LoginException, match="Invalid credentials"):
            await use_case.execute(request)

    async def test_inactive_user_raises_exception(
        self, login_use_case, mock_uow, mock_user
    ):
        mock_user.is_active = False
        mock_uow.user_repo.get_by_email = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="test@example.com", password="secret")

        with pytest.raises(LoginException, match="User is not active"):
            await login_use_case.execute(request)

    async def test_session_created_with_correct_jti(
        self, login_use_case, mock_uow, mock_user
    ):
        mock_uow.user_repo.get_by_email = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="test@example.com", password="secret")
        await login_use_case.execute(request)

        mock_uow.session_repo.create.assert_called_once()
        session = mock_uow.session_repo.create.call_args[0][0]
        assert session.user_id == mock_user.id
        assert session.jti == "refresh-jti"

    async def test_token_service_called_with_user_id(
        self, login_use_case, mock_uow, mock_user
    ):
        mock_uow.user_repo.get_by_email = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.get_by_email_or_phone = AsyncMock(return_value=mock_user)

        request = LoginRequestDTO(login="test@example.com", password="secret")
        await login_use_case.execute(request)

        login_use_case.token_service.create_access_token.assert_called_once_with(
            mock_user.id
        )
        login_use_case.token_service.create_refresh_token.assert_called_once_with(
            mock_user.id
        )
