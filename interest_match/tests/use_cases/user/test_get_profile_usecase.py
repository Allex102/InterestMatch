from unittest.mock import AsyncMock, MagicMock

import pytest

from interest_match.src.application.dto.user.response import UserResponseDTO
from interest_match.src.application.exceptions import UserNotFoundException
from interest_match.src.application.use_cases.user.get import GetProfileUseCase
from interest_match.tests.factories.entities import UserFactory
from interest_match.tests.factories.uow import UnitOfWorkFactory
from interest_match.tests.factories.entities import CountryFactory, CityFactory


@pytest.fixture
def mock_user():
    country = CountryFactory.create()
    city = CityFactory.create()
    return UserFactory.create(country=country, city=city)


@pytest.fixture
def mock_uow():
    return UnitOfWorkFactory.create()


@pytest.fixture
def get_profile_use_case(mock_uow):
    return GetProfileUseCase(uow=mock_uow)


class TestGetProfileUseCase:
    async def test_success(self, get_profile_use_case, mock_uow, mock_user):
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)

        result = await get_profile_use_case.execute(mock_user.id)

        assert isinstance(result, UserResponseDTO)
        assert result.id == mock_user.id
        assert result.email == mock_user.email
        assert result.first_name == mock_user.first_name
        assert result.last_name == mock_user.last_name

    async def test_not_found_raises_exception(self, get_profile_use_case, mock_uow):
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=None)

        with pytest.raises(UserNotFoundException, match="User not found"):
            await get_profile_use_case.execute("non-existent-id")

    async def test_calls_user_repo_with_correct_id(
        self, get_profile_use_case, mock_uow, mock_user
    ):
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)

        await get_profile_use_case.execute(mock_user.id)

        mock_uow.user_repo.get_by_id.assert_called_once_with(mock_user.id)

    async def test_response_contains_country_and_city(
        self,
        get_profile_use_case,
        mock_uow,
        mock_user,
    ):
        country_mock = MagicMock()
        country_mock.name = "TestCountry"

        city_mock = MagicMock()
        city_mock.name = "TestCity"

        user_with_country = MagicMock()
        user_with_country.id = mock_user.id
        user_with_country.first_name = mock_user.first_name
        user_with_country.last_name = mock_user.last_name
        user_with_country.middle_name = mock_user.middle_name
        user_with_country.email = mock_user.email
        user_with_country.phone_number = mock_user.phone_number
        user_with_country.country = country_mock
        user_with_country.city = city_mock
        user_with_country.date_of_birth = mock_user.date_of_birth
        user_with_country.user_type = mock_user.user_type
        user_with_country.verification_status = mock_user.verification_status
        user_with_country.gender = mock_user.gender
        user_with_country.is_active = mock_user.is_active
        user_with_country.note = mock_user.note
        user_with_country.last_activity = mock_user.last_activity
        user_with_country.created_at = mock_user.created_at
        user_with_country.updated_at = mock_user.updated_at

        mock_uow.user_repo.get_by_id = AsyncMock(return_value=user_with_country)

        result = await get_profile_use_case.execute(mock_user.id)

        assert result.country_name == "TestCountry"
        assert result.city_name == "TestCity"
