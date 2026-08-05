from abc import ABC, abstractmethod
from typing import Sequence


class PasswordHasherInterface(ABC):
    @abstractmethod
    async def hash(self, password: str) -> str:
        pass

    @abstractmethod
    async def verify(self, plain: str, hashed: str) -> bool:
        pass

    @abstractmethod
    def validate_strength(self, password: str) -> Sequence[str]:
        pass
