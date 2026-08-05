from unittest.mock import AsyncMock

import pytest

from interest_match.src.application.exceptions import UserDeactivatedException
from interest_match.src.application.use_cases.user.deactivate import (
    DeactivateUserUseCase,
)
from interest_match.tests.factories.entities import UserFactory
from interest_match.tests.factories.uow import UnitOfWorkFactory


@pytest.fixture
def mock_user():
    return UserFactory.create()


@pytest.fixture
def mock_uow(mock_user):
    uow = UnitOfWorkFactory.create()
    uow.user_repo.deactivate = AsyncMock(return_value=mock_user)
    return uow


@pytest.fixture
def deactivate_use_case(mock_uow):
    return DeactivateUserUseCase(uow=mock_uow)


class TestDeactivateUserUseCase:
    async def test_success(self, deactivate_use_case, mock_uow, mock_user):
        result = await deactivate_use_case.execute(mock_user.id)

        assert result is None
        mock_uow.commit.assert_called_once()
        mock_uow.user_repo.deactivate.assert_called_once_with(mock_user.id)

    async def test_user_not_found_raises_exception(self, deactivate_use_case, mock_uow):
        mock_uow.user_repo.deactivate = AsyncMock(return_value=None)

        with pytest.raises(
            UserDeactivatedException, match="User not found or already deactivated"
        ):
            await deactivate_use_case.execute("non-existent-id")

    async def test_calls_repo_deactivate(
        self, deactivate_use_case, mock_uow, mock_user
    ):
        mock_user_id = mock_user.id
        await deactivate_use_case.execute(mock_user_id)

        deactivate_use_case.uow.user_repo.deactivate.assert_called_once_with(
            mock_user_id
        )

    async def test_commit_called_after_deactivate(
        self, deactivate_use_case, mock_uow, mock_user
    ):
        mock_uow.user_repo.deactivate = AsyncMock(return_value=mock_user)

        await deactivate_use_case.execute(mock_user.id)

        mock_uow.user_repo.deactivate.assert_called_once()
        mock_uow.commit.assert_called_once()
