from datetime import date

from interest_match.src.domain.exceptions import InvalidAgeException


class AgeService:
    MIN_AGE = 14

    @staticmethod
    def calculate(date_of_birth: date) -> int:
        today = date.today()

        if date_of_birth > today:
            raise InvalidAgeException("Date of birth cannot be in the future")

        return (
            today.year
            - date_of_birth.year
            - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
        )

    @classmethod
    def validate(cls, date_of_birth: date) -> None:
        age = cls.calculate(date_of_birth)

        if age < cls.MIN_AGE:
            raise InvalidAgeException(f"User must be at least {cls.MIN_AGE} years old.")
