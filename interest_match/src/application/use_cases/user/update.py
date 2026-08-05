from uuid import UUID

from interest_match.src.application.dto.user import (
    UpdateUserRequestDTO,
    UpdateUserResponseDTO,
)
from interest_match.src.application.exceptions import (
    UserNotFoundException,
    CityNotFoundException,
    CountryNotFoundException,
    CityDoesNotBelongToCountryException,
)
from interest_match.src.application.exceptions import (
    EmailAlreadyExistsException,
    PhoneAlreadyExistsException,
)
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.domain.services.user.age import AgeService
from interest_match.src.domain.value_objects.user import Email, Phone
from interest_match.src.application.mappers.user import UserMapper


class UpdateProfileUseCase:
    def __init__(
        self,
        uow: UnitOfWorkUser,
        age_service: AgeService,
    ):
        self.uow = uow
        self.age_service = age_service

    async def execute(
        self, user_id: UUID, request: UpdateUserRequestDTO
    ) -> UpdateUserResponseDTO:
        async with self.uow:
            user_repo = self.uow.user_repo
            country_repo = self.uow.country_repo
            city_repo = self.uow.city_repo

            user = await user_repo.get_by_id(user_id)
            if not user:
                raise UserNotFoundException("User not found")

            email_str = None
            if request.email is not None:
                email_obj = Email(request.email)
                email_str = str(email_obj)
                if request.email != user.email and await user_repo.exists_by_email(
                    email_str
                ):
                    raise EmailAlreadyExistsException("Email already exists")

            phone_str = None
            if request.phone_number is not None:
                phone_obj = Phone(request.phone_number)
                phone_str = str(phone_obj)
                if (
                    request.phone_number != user.phone_number
                    and await user_repo.exists_by_phone_number(phone_str)
                ):
                    raise PhoneAlreadyExistsException("Phone number already exists")

            if request.date_of_birth is not None:
                self.age_service.validate(request.date_of_birth)

            country_id = request.country_id
            if country_id is not None:
                country = await country_repo.get_by_id(country_id)
                if not country:
                    raise CountryNotFoundException("Country not found")
            else:
                country = user.country

            city_id = request.city_id
            if city_id is not None:
                city = await city_repo.get_by_id(city_id)
                if not city:
                    raise CityNotFoundException("City not found")
            else:
                city = user.city

            if city.country_id != country.id:
                raise CityDoesNotBelongToCountryException("City not belong to country")

            if request.first_name is not None:
                user.first_name = request.first_name
            if request.last_name is not None:
                user.last_name = request.last_name
            if request.middle_name is not None:
                user.middle_name = request.middle_name
            if email_str is not None:
                user.email = email_str
            if phone_str is not None:
                user.phone_number = phone_str
            if request.gender is not None:
                user.gender = request.gender
            if country is not None:
                user.country_id = country.id
            if city is not None:
                user.city_id = city.id
            if request.date_of_birth is not None:
                user.date_of_birth = request.date_of_birth

            updated = await user_repo.update(user)
            await self.uow.commit()

        return UserMapper.to_update_response(updated)
