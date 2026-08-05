from interest_match.src.application.dto.user import (
    RegisterUserRequestDTO,
    RegisterUserResponseDTO,
)
from interest_match.src.application.exceptions import (
    CityNotFoundException,
    CountryNotFoundException,
    CityDoesNotBelongToCountryException,
)
from interest_match.src.application.exceptions import (
    PhoneAlreadyExistsException,
    EmailAlreadyExistsException,
)
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)
from interest_match.src.domain.models.user import User
from interest_match.src.domain.services.user.age import AgeService
from interest_match.src.domain.value_objects.user import Email, Phone


class RegisterUserUseCase:
    def __init__(
        self,
        uow: UnitOfWorkUser,
        password_hasher: PasswordHasherInterface,
        age_service: AgeService,
    ):
        self.uow = uow
        self.password_hasher = password_hasher
        self.age_service = age_service

    async def execute(self, request: RegisterUserRequestDTO) -> RegisterUserResponseDTO:
        email = Email(request.email)
        phone = Phone(request.phone_number)

        self.age_service.validate(request.date_of_birth)
        self.password_hasher.validate_strength(request.password)

        async with self.uow:
            user_repo = self.uow.user_repo
            country_repo = self.uow.country_repo
            city_repo = self.uow.city_repo

            if await user_repo.exists_by_email(str(email)):
                raise EmailAlreadyExistsException("Email already exists")
            if await user_repo.exists_by_phone_number(str(phone)):
                raise PhoneAlreadyExistsException("Phone number already exists")

            country = await country_repo.get_by_id(request.country_id)
            city = await city_repo.get_by_id(request.city_id)

            if not country:
                raise CountryNotFoundException("Country not found")
            if not city:
                raise CityNotFoundException("City not found")
            if city.country_id != country.id:
                raise CityDoesNotBelongToCountryException("City not belong to country")

            password_hash = await self.password_hasher.hash(request.password)

            user = User(
                first_name=request.first_name,
                last_name=request.last_name,
                middle_name=request.middle_name,
                email=str(email),
                phone_number=str(phone),
                password_hash=password_hash,
                gender=request.gender,
                country_id=country.id,
                city_id=city.id,
                date_of_birth=request.date_of_birth,
            )

            created = await user_repo.create(user)
            await self.uow.commit()

        return RegisterUserResponseDTO(
            id=created.id,
            first_name=created.first_name,
            last_name=created.last_name,
            middle_name=created.middle_name,
            email=created.email,
            phone_number=created.phone_number,
            verification_status=created.verification_status,
        )
