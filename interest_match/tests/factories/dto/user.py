from __future__ import annotations

from datetime import date
from uuid import UUID

from interest_match.src.application.dto.user import (
    RegisterUserRequestDTO,
    LoginRequestDTO,
    LogoutRequestDTO,
    UpdateUserRequestDTO,
    ChangePasswordRequestDTO,
)

from interest_match.src.domain.value_objects.user import Gender


class LoginDTOFactory:
    """
    Factory for LoginRequestDTO.
    """

    @staticmethod
    def create(
        *,
        login: str = "test@example.com",
        password: str = "Secret123!",
        **overrides,
    ) -> LoginRequestDTO:

        data = {
            "login": login,
            "password": password,
        }

        data.update(overrides)

        return LoginRequestDTO(**data)


class LogoutDTOFactory:
    """
    Factory for LogoutRequestDTO.
    """

    @staticmethod
    def create(
        *,
        refresh_token: str = "jwt.refresh-token",
        **overrides,
    ) -> LogoutRequestDTO:

        data = {
            "refresh_token": refresh_token,
        }

        data.update(overrides)

        return LogoutRequestDTO(**data)


class RegisterUserDTOFactory:
    """
    Factory for RegisterUserRequestDTO.
    """

    @staticmethod
    def create(
        *,
        first_name: str = "Test",
        last_name: str = "User",
        middle_name: str | None = "Middle",
        email: str = "test@example.com",
        phone_number: str = "+71234567890",
        password: str = "Secret123!",
        gender: Gender = Gender.male,
        country_id: UUID,
        city_id: UUID,
        date_of_birth: date = date(1990, 1, 1),
        **overrides,
    ) -> RegisterUserRequestDTO:

        data = {
            "first_name": first_name,
            "last_name": last_name,
            "middle_name": middle_name,
            "email": email,
            "phone_number": phone_number,
            "password": password,
            "gender": gender,
            "country_id": country_id,
            "city_id": city_id,
            "date_of_birth": date_of_birth,
        }

        data.update(overrides)

        return RegisterUserRequestDTO(**data)


class UpdateUserDTOFactory:
    """
    Factory for UpdateUserRequestDTO.
    """

    @staticmethod
    def create(
        *,
        first_name: str | None = None,
        last_name: str | None = None,
        middle_name: str | None = None,
        email: str | None = None,
        phone_number: str | None = None,
        gender: Gender | None = None,
        country_id: UUID | None = None,
        city_id: UUID | None = None,
        date_of_birth: date | None = None,
        **overrides,
    ) -> UpdateUserRequestDTO:

        data = {
            "first_name": first_name,
            "last_name": last_name,
            "middle_name": middle_name,
            "email": email,
            "phone_number": phone_number,
            "gender": gender,
            "country_id": country_id,
            "city_id": city_id,
            "date_of_birth": date_of_birth,
        }

        data.update(overrides)

        return UpdateUserRequestDTO(**data)


class ChangePasswordDTOFactory:
    @staticmethod
    def create(
        *,
        old_password: str = "OldPassword123!",
        new_password: str = "NewPassword123!",
        **overrides,
    ) -> ChangePasswordRequestDTO:

        data = {
            "old_password": old_password,
            "new_password": new_password,
        }

        data.update(overrides)

        return ChangePasswordRequestDTO(**data)


class DeactivateUserDTOFactory:
    @staticmethod
    def create(
        *,
        user_id: UUID,
        **overrides,
    ) -> None:

        data = {
            "user_id": user_id,
        }

        data.update(overrides)
