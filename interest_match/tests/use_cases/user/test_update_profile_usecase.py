from unittest.mock import AsyncMock, MagicMock

import pytest

from interest_match.src.application.dto.user.request import UpdateUserRequestDTO
from interest_match.src.application.exceptions import (
    UserNotFoundException,
    EmailAlreadyExistsException,
    PhoneAlreadyExistsException,
)
from interest_match.src.application.use_cases.user.update import UpdateProfileUseCase
from interest_match.src.domain.services.user.age import AgeService
from interest_match.src.domain.value_objects.user import Gender
from interest_match.tests.factories.entities import (
    UserFactory,
    CountryFactory,
    CityFactory,
)
from interest_match.tests.factories.uow import UnitOfWorkFactory


@pytest.fixture
def mock_user():
    return UserFactory.create(
        first_name="OldName",
        last_name="OldLast",
        middle_name="OldMiddle",
        country=CountryFactory.create(),
        city=CityFactory.create(),
    )


@pytest.fixture
def mock_uow(mock_user):
    uow = UnitOfWorkFactory.create()
    uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)
    uow.user_repo.update = AsyncMock(return_value=mock_user)
    uow.user_repo.exists_by_email = AsyncMock(return_value=False)
    uow.user_repo.exists_by_phone_number = AsyncMock(return_value=False)
    return uow


@pytest.fixture
def mock_age_service():
    return MagicMock(spec=AgeService)


@pytest.fixture
def update_use_case(mock_uow, mock_age_service):
    return UpdateProfileUseCase(uow=mock_uow, age_service=mock_age_service)


class TestUpdateProfileUseCase:
    async def test_success_partial_update(self, update_use_case, mock_uow, mock_user):
        update_use_case.uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)

        request = UpdateUserRequestDTO(first_name="NewName")
        result = await update_use_case.execute(mock_user.id, request)

        assert result.first_name == "NewName"
        mock_uow.commit.assert_called_once()

    async def test_full_update(self, update_use_case, mock_uow, mock_user):
        updated_user = MagicMock()
        updated_user.id = mock_user.id
        updated_user.first_name = "NewFirst"
        updated_user.last_name = "NewLast"
        updated_user.middle_name = "NewMiddle"
        updated_user.email = "new@example.com"
        updated_user.phone_number = "+79999999999"
        updated_user.gender = Gender.female
        updated_user.country = MagicMock()
        updated_user.country.name = "Country"
        updated_user.city = MagicMock()
        updated_user.city.name = "City"
        updated_user.date_of_birth = mock_user.date_of_birth
        updated_user.user_type = mock_user.user_type
        updated_user.verification_status = mock_user.verification_status
        updated_user.is_active = mock_user.is_active
        updated_user.note = mock_user.note
        updated_user.last_activity = mock_user.last_activity
        updated_user.created_at = mock_user.created_at
        updated_user.updated_at = mock_user.updated_at

        mock_uow.user_repo.update = AsyncMock(return_value=updated_user)
        mock_uow.user_repo.exists_by_email = AsyncMock(return_value=False)
        mock_uow.user_repo.exists_by_phone_number = AsyncMock(return_value=False)

        use_case = UpdateProfileUseCase(
            uow=mock_uow,
            age_service=MagicMock(spec=AgeService),
        )

        request = UpdateUserRequestDTO(
            first_name="NewFirst",
            last_name="NewLast",
            middle_name="NewMiddle",
            email="new@example.com",
            phone_number="+79999999999",
            gender=Gender.female,
        )
        result = await use_case.execute(mock_user.id, request)

        assert result.first_name == "NewFirst"
        assert result.last_name == "NewLast"
        assert result.email == "new@example.com"

    async def test_user_not_found_raises_exception(self, update_use_case, mock_uow):
        update_use_case.uow.user_repo.get_by_id = AsyncMock(return_value=None)

        request = UpdateUserRequestDTO(first_name="NewName")

        with pytest.raises(UserNotFoundException, match="User not found"):
            await update_use_case.execute("non-existent-id", request)

    async def test_duplicate_email_raises_exception(self, update_use_case, mock_user):
        mock_uow = UnitOfWorkFactory.create()
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.exists_by_email = AsyncMock(return_value=True)
        mock_uow.user_repo.update = AsyncMock()

        use_case = UpdateProfileUseCase(
            uow=mock_uow,
            age_service=MagicMock(spec=AgeService),
        )

        request = UpdateUserRequestDTO(email="existing@example.com")

        with pytest.raises(EmailAlreadyExistsException, match="Email already exists"):
            await use_case.execute(mock_user.id, request)

    async def test_duplicate_phone_raises_exception(self, update_use_case, mock_user):
        mock_uow = UnitOfWorkFactory.create()
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)
        mock_uow.user_repo.exists_by_phone_number = AsyncMock(return_value=True)
        mock_uow.user_repo.update = AsyncMock()

        use_case = UpdateProfileUseCase(
            uow=mock_uow,
            age_service=MagicMock(spec=AgeService),
        )

        request = UpdateUserRequestDTO(phone_number="+79999999999")

        with pytest.raises(
            PhoneAlreadyExistsException, match="Phone number already exists"
        ):
            await use_case.execute(mock_user.id, request)

    async def test_same_email_does_not_raise(
        self, update_use_case, mock_uow, mock_user
    ):
        mock_user.country = CountryFactory.create()
        mock_user.city = CityFactory.create(country_id=mock_user.country.id)

        mock_uow2 = UnitOfWorkFactory.create()
        mock_uow2.user_repo.get_by_id = AsyncMock(return_value=mock_user)
        mock_uow2.user_repo.exists_by_email = AsyncMock(return_value=True)
        mock_uow2.user_repo.update = AsyncMock()

        use_case = UpdateProfileUseCase(
            uow=mock_uow2,
            age_service=MagicMock(spec=AgeService),
        )

        request = UpdateUserRequestDTO(email=mock_user.email)
        # не должно падать - email совпадает с текущим
        await use_case.execute(mock_user.id, request)

    async def test_age_validation_called(self, update_use_case, mock_uow, mock_user):
        mock_age_service = MagicMock(spec=AgeService)
        use_case = UpdateProfileUseCase(uow=mock_uow, age_service=mock_age_service)
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)

        request = UpdateUserRequestDTO(date_of_birth="1995-06-15")
        await use_case.execute(mock_user.id, request)

        mock_age_service.validate.assert_called_once()

    async def test_update_called_on_repo(self, update_use_case, mock_uow, mock_user):
        mock_uow.user_repo.get_by_id = AsyncMock(return_value=mock_user)

        request = UpdateUserRequestDTO(first_name="Updated")
        await update_use_case.execute(mock_user.id, request)

        mock_uow.user_repo.update.assert_called_once()
