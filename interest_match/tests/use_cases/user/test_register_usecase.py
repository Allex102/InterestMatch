from unittest.mock import AsyncMock, MagicMock

import pytest

from interest_match.src.application.dto.user.response import RegisterUserResponseDTO
from interest_match.src.application.dto.user.request import RegisterUserRequestDTO
from interest_match.src.application.exceptions import (
    CityDoesNotBelongToCountryException,
    CityNotFoundException,
    CountryNotFoundException,
    EmailAlreadyExistsException,
    PhoneAlreadyExistsException,
)
from interest_match.src.domain.services.user.age import AgeService
from interest_match.tests.factories.entities import (
    CountryFactory,
    CityFactory,
    UserFactory,
)
from interest_match.tests.factories.uow import UnitOfWorkFactory


@pytest.fixture
def sample_register_data() -> RegisterUserRequestDTO:
    return RegisterUserRequestDTO(
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        phone_number="+1234567890",
        password="SecurePass123!",
        gender="male",
        country_id="660e8400-e29b-41d4-a716-446655440001",
        city_id="770e8400-e29b-41d4-a716-446655440002",
        date_of_birth="1990-01-01",
    )


@pytest.fixture
def mock_uow(sample_register_data):
    country = CountryFactory.create(id=sample_register_data.country_id)
    city = CityFactory.create(id=sample_register_data.city_id, country_id=country.id)
    uow = UnitOfWorkFactory.create()
    uow.user_repo.exists_by_email = AsyncMock(return_value=False)
    uow.user_repo.exists_by_phone_number = AsyncMock(return_value=False)
    uow.country_repo.get_by_id = AsyncMock(return_value=country)
    uow.city_repo.get_by_id = AsyncMock(return_value=city)
    return uow


@pytest.fixture
def mock_password_hasher():
    return MagicMock()


@pytest.fixture
def mock_age_service():
    return MagicMock(spec=AgeService)


@pytest.fixture
def register_use_case(mock_uow, mock_password_hasher, mock_age_service):
    from interest_match.src.application.use_cases.user.register import (
        RegisterUserUseCase,
    )

    return RegisterUserUseCase(
        uow=mock_uow,
        password_hasher=mock_password_hasher,
        age_service=mock_age_service,
    )


class TestRegisterUserUseCase:
    async def test_success(
        self, register_use_case, mock_uow, mock_password_hasher, sample_register_data
    ):
        mock_password_hasher.hash = AsyncMock(return_value="hashed_password")
        mock_uow.user_repo.create = AsyncMock()
        mock_uow.user_repo.create.return_value = UserFactory.create(
            first_name=sample_register_data.first_name,
            last_name=sample_register_data.last_name,
            middle_name=sample_register_data.middle_name,
            email=sample_register_data.email,
            phone_number=sample_register_data.phone_number,
            country_id=sample_register_data.country_id,
            city_id=sample_register_data.city_id,
            date_of_birth=sample_register_data.date_of_birth,
            gender=sample_register_data.gender,
        )

        result = await register_use_case.execute(sample_register_data)

        assert isinstance(result, RegisterUserResponseDTO)
        assert result.first_name == sample_register_data.first_name
        assert result.last_name == sample_register_data.last_name
        assert result.email == sample_register_data.email
        assert result.phone_number == sample_register_data.phone_number
        mock_uow.commit.assert_called_once()
        mock_password_hasher.hash.assert_called_once_with(sample_register_data.password)
        mock_password_hasher.validate_strength.assert_called_once_with(
            sample_register_data.password
        )

    async def test_duplicate_email_raises_exception(
        self, register_use_case, mock_uow, sample_register_data
    ):
        mock_uow.user_repo.exists_by_email = AsyncMock(return_value=True)

        with pytest.raises(EmailAlreadyExistsException, match="Email already exists"):
            await register_use_case.execute(sample_register_data)

    async def test_duplicate_phone_raises_exception(
        self, register_use_case, mock_uow, sample_register_data
    ):
        mock_uow.user_repo.exists_by_email = AsyncMock(return_value=False)
        mock_uow.user_repo.exists_by_phone_number = AsyncMock(return_value=True)

        with pytest.raises(
            PhoneAlreadyExistsException, match="Phone number already exists"
        ):
            await register_use_case.execute(sample_register_data)

    async def test_country_not_found_raises_exception(
        self, register_use_case, mock_uow, sample_register_data
    ):
        mock_uow.country_repo.get_by_id = AsyncMock(return_value=None)

        with pytest.raises(CountryNotFoundException, match="Country not found"):
            await register_use_case.execute(sample_register_data)

    async def test_city_not_found_raises_exception(
        self, register_use_case, mock_uow, sample_register_data
    ):
        mock_uow.city_repo.get_by_id = AsyncMock(return_value=None)

        with pytest.raises(CityNotFoundException, match="City not found"):
            await register_use_case.execute(sample_register_data)

    async def test_city_does_not_belong_to_country_raises_exception(
        self,
        register_use_case,
        mock_uow,
        sample_register_data,
    ):
        mock_uow.country_repo.get_by_id = AsyncMock(
            return_value=CountryFactory.create(id="different-country-id")
        )
        mock_uow.city_repo.get_by_id = AsyncMock(
            return_value=CityFactory.create(id=sample_register_data.city_id)
        )

        with pytest.raises(
            CityDoesNotBelongToCountryException, match="City not belong to country"
        ):
            await register_use_case.execute(sample_register_data)

    async def test_create_called_with_correct_user(
        self, register_use_case, mock_uow, mock_password_hasher, sample_register_data
    ):
        mock_password_hasher.hash = AsyncMock(return_value="hashed_password")
        created_user = UserFactory.create(
            first_name=sample_register_data.first_name,
            last_name=sample_register_data.last_name,
            middle_name=sample_register_data.middle_name,
            email=sample_register_data.email,
            phone_number=sample_register_data.phone_number,
            country_id=sample_register_data.country_id,
            city_id=sample_register_data.city_id,
            date_of_birth=sample_register_data.date_of_birth,
            gender=sample_register_data.gender,
        )
        mock_uow.user_repo.create = AsyncMock(return_value=created_user)

        await register_use_case.execute(sample_register_data)

        mock_uow.user_repo.create.assert_called_once()
        called_user = mock_uow.user_repo.create.call_args[0][0]
        assert called_user.first_name == sample_register_data.first_name
        assert called_user.email == sample_register_data.email
        assert called_user.password_hash == "hashed_password"

    async def test_age_validation_called(
        self,
        register_use_case,
        mock_age_service,
        mock_password_hasher,
        sample_register_data,
    ):
        mock_password_hasher.hash = AsyncMock(return_value="hashed_password")
        await register_use_case.execute(sample_register_data)

        mock_age_service.validate.assert_called_once()
