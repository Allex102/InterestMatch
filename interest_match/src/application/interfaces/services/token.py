from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID
from datetime import datetime

from interest_match.src.domain.value_objects.user import TokenType


@dataclass(frozen=True, slots=True)
class TokenPayload:
    sub: UUID
    jti: str
    exp: datetime
    type: TokenType


class TokenInterface(ABC):
    @abstractmethod
    def create_access_token(self, user_id: UUID) -> TokenPayload:
        pass

    @abstractmethod
    def create_refresh_token(self, user_id: UUID) -> TokenPayload:
        pass

    @abstractmethod
    def encode(self, token: str) -> TokenPayload:
        pass

    @abstractmethod
    def decode(self, token: str) -> TokenPayload:
        pass

    @abstractmethod
    async def verify_and_refresh(self, refresh_token: str) -> TokenPayload:
        pass
