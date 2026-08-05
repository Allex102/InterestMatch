import re
from dataclasses import dataclass

from interest_match.src.domain.exceptions import InvalidPhoneException

PHONE_PATTERN = re.compile(r"^\+[1-9]\d{1,14}$")


@dataclass(frozen=True, slots=True)
class Phone:
    value: str

    @classmethod
    def is_valid(cls, value: str) -> bool:
        cleaned = (
            value.strip()
            .replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )
        return bool(PHONE_PATTERN.fullmatch(cleaned))

    def __post_init__(self):
        value = (
            self.value.strip()
            .replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )

        if not PHONE_PATTERN.fullmatch(value):
            raise InvalidPhoneException(f"Invalid phone: {value}")

        object.__setattr__(self, "value", value)

    def __str__(self) -> str:
        return self.value

    def __repr__(self) -> str:
        return f"Phone({self.value!r})"
