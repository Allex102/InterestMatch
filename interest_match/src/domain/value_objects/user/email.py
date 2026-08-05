from dataclasses import dataclass
from email_validator import validate_email, EmailNotValidError

from interest_match.src.domain.exceptions import InvalidEmailException


@dataclass(frozen=True, slots=True)
class Email:
    value: str

    @classmethod
    def is_valid(cls, value: str) -> bool:
        try:
            validate_email(value, check_deliverability=False)
            return True
        except EmailNotValidError:
            return False

    def __post_init__(self):
        try:
            result = validate_email(self.value, check_deliverability=False)
        except Exception:
            raise InvalidEmailException("Invalid email")

        object.__setattr__(self, "value", result.normalized)

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return f"Email({self.value!r})"
