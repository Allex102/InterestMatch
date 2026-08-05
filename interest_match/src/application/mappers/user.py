from interest_match.src.domain.models.user.user import User
from interest_match.src.application.dto.user.response import (
    UserResponseDTO,
    UpdateUserResponseDTO,
)


class UserMapper:
    @staticmethod
    def to_response(user: User) -> UserResponseDTO:
        return UserResponseDTO(
            id=user.id,
            first_name=user.first_name,
            last_name=user.last_name,
            middle_name=user.middle_name,
            email=user.email,
            phone_number=user.phone_number,
            country_name=user.country.name,
            city_name=user.city.name,
            date_of_birth=user.date_of_birth,
            verification_status=user.verification_status,
            gender=user.gender,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    @staticmethod
    def to_update_response(user: User) -> UpdateUserResponseDTO:
        return UpdateUserResponseDTO(
            first_name=user.first_name,
            last_name=user.last_name,
            middle_name=user.middle_name,
            email=user.email,
            phone_number=user.phone_number,
            country_name=user.country.name if user.country else None,
            city_name=user.city.name if user.city else None,
            gender=user.gender,
            date_of_birth=user.date_of_birth,
        )
