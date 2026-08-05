from passlib.context import CryptContext
from starlette.concurrency import run_in_threadpool

from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)

from interest_match.src.domain.exceptions import PasswordStrengthException

pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


class PasswordService(PasswordHasherInterface):
    async def hash(self, password: str) -> str:
        return await run_in_threadpool(pwd_context.hash, password)

    async def verify(self, plain: str, hashed: str) -> bool:
        return await run_in_threadpool(pwd_context.verify, plain, hashed)

    @staticmethod
    def validate_strength(password: str) -> list[str] | None:
        errors: list[str] = []

        if len(password) < 8:
            errors.append("Password must be at least 8 characters long")

        if not any(c.isupper() for c in password):
            errors.append("Password must contain at least one uppercase letter")

        if not any(c.islower() for c in password):
            errors.append("Password must contain at least one lowercase letter")

        if not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one digit")

        if not any(c in "!@#$%^&*()-_=+[]{}|;:',.<>?/" for c in password):
            errors.append("Password must contain at least one special character")

        if errors:
            raise PasswordStrengthException("\n".join(errors))

        return
