from enum import StrEnum


class Gender(StrEnum):
    male = "male"
    female = "female"


class UserType(StrEnum):
    user = "entities"
    staff = "staff"
    admin = "admin"
    superuser = "superuser"


class VerificationStatus(StrEnum):
    unverified = "unverified"
    verified = "verified"


class TokenType(StrEnum):
    access = "access"
    refresh = "refresh"
