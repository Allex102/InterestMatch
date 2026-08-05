from enum import StrEnum

from interest_match.src.domain.exceptions import CoreException


class ErrorCode(StrEnum):
    INVALID_CITY = "INVALID_CITY"
    INVALID_COUNTRY = "INVALID_COUNTRY"
    INVALID_LOGIN = "INVALID_LOGIN"
    INVALID_USER = "INVALID_USER"
    INVALID_TOKEN = "INVALID_TOKEN"


# ── User ──────────────────────────
class LoginException(CoreException):
    code: str = ErrorCode.INVALID_LOGIN
    status_code: int = 401


class UserNotFoundException(CoreException):
    code: str = ErrorCode.INVALID_USER
    status_code = 404


class UserDeactivatedException(CoreException):
    code: str = ErrorCode.INVALID_USER
    status_code = 400


class InvalidTokenException(CoreException):
    code: str = ErrorCode.INVALID_TOKEN
    status_code = 401


class EmailAlreadyExistsException(CoreException):
    code = "EMAIL_ALREADY_EXISTS"
    status_code = 409


class PhoneAlreadyExistsException(CoreException):
    code = "PHONE_ALREADY_EXISTS"
    status_code = 409


# ── Country ──────────────────────────
class CountryNotFoundException(CoreException):
    code: str = ErrorCode.INVALID_COUNTRY
    status_code = 400


# ── City ──────────────────────────
class CityNotFoundException(CoreException):
    code: str = ErrorCode.INVALID_CITY
    status_code = 400


class CityDoesNotBelongToCountryException(CoreException):
    code: str = ErrorCode.INVALID_CITY
    status_code = 400
