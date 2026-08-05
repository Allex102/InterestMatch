from unittest.mock import AsyncMock, MagicMock

import pytest

from interest_match.src.application.dto.user.request import LogoutRequestDTO
from interest_match.src.application.exceptions import (
    LoginException,
    InvalidTokenException,
)
from interest_match.src.application.use_cases.user.logout import LogoutUseCase
from interest_match.src.domain.value_objects.user import TokenType
from interest_match.tests.factories.uow import UnitOfWorkFactory
from interest_match.tests.factories.mockes import TokenServiceMockFactory


@pytest.fixture
def mock_uow():
    return UnitOfWorkFactory.create()


@pytest.fixture
def mock_token_service():
    return TokenServiceMockFactory.create()


@pytest.fixture
def logout_use_case(mock_uow, mock_token_service):
    return LogoutUseCase(
        uow=mock_uow,
        token_service=mock_token_service,
    )


class TestLogoutUseCase:
    async def test_success(self, logout_use_case, mock_uow, mock_token_service):
        mock_token_service.decode.return_value.jti = "test-jti"
        mock_token_service.decode.return_value.sub = (
            "550e8400-e29b-41d4-a716-446655440000"
        )
        mock_token_service.decode.return_value.type = TokenType.refresh

        mock_session = MagicMock()
        mock_session.user_id = "550e8400-e29b-41d4-a716-446655440000"
        mock_session.revoked_at = None
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=mock_session)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")
        await logout_use_case.execute(dto)

        mock_uow.commit.assert_called_once()
        mock_uow.session_repo.revoke.assert_called_once_with("test-jti")

    async def test_invalid_token_raises_exception(self, logout_use_case):
        logout_use_case.token_service.decode = MagicMock(
            side_effect=Exception("invalid")
        )

        dto = LogoutRequestDTO(refresh_token="invalid.token")

        with pytest.raises(InvalidTokenException, match="Invalid refresh token"):
            await logout_use_case.execute(dto)

    async def test_session_not_found_raises_exception(self, logout_use_case, mock_uow):
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=None)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")

        with pytest.raises(LoginException, match="Session not found"):
            await logout_use_case.execute(dto)

    async def test_already_revoked_session_raises_exception(
        self, logout_use_case, mock_uow
    ):
        mock_session = MagicMock()
        mock_session.user_id = "550e8400-e29b-41d4-a716-446655440000"
        mock_session.revoked_at = "2024-01-01"
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=mock_session)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")

        with pytest.raises(LoginException, match="Session already revoked"):
            await logout_use_case.execute(dto)

    async def test_wrong_user_session_raises_exception(self, logout_use_case, mock_uow):
        mock_session = MagicMock()
        mock_session.user_id = "different-entities-id"
        mock_session.revoked_at = None
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=mock_session)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")

        with pytest.raises(
            LoginException, match="Session does not belong to this entities"
        ):
            await logout_use_case.execute(dto)

    async def test_access_token_raises_exception(
        self, logout_use_case, mock_uow, mock_token_service
    ):
        mock_token_service.decode.return_value.jti = "test-jti"
        mock_token_service.decode.return_value.sub = (
            "550e8400-e29b-41d4-a716-446655440000"
        )
        mock_token_service.decode.return_value.type = "access"

        mock_session = MagicMock()
        mock_session.user_id = "550e8400-e29b-41d4-a716-446655440000"
        mock_session.revoked_at = None
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=mock_session)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")

        with pytest.raises(InvalidTokenException, match="Token is not refresh token"):
            await logout_use_case.execute(dto)

    async def test_revoke_called_with_correct_jti(
        self, logout_use_case, mock_uow, mock_token_service
    ):
        mock_token_service.decode.return_value.jti = "target-jti"
        mock_token_service.decode.return_value.sub = (
            "550e8400-e29b-41d4-a716-446655440000"
        )
        mock_token_service.decode.return_value.type = TokenType.refresh

        mock_session = MagicMock()
        mock_session.user_id = "550e8400-e29b-41d4-a716-446655440000"
        mock_session.revoked_at = None
        mock_uow.session_repo.get_by_jti = AsyncMock(return_value=mock_session)

        dto = LogoutRequestDTO(refresh_token="test.refresh.token")
        await logout_use_case.execute(dto)

        mock_uow.session_repo.revoke.assert_called_once_with("target-jti")
