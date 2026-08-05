from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from interest_match.src.domain.models.user import UserSession


class UserSessionRepository(ABC):
    @abstractmethod
    async def create(self, session: UserSession) -> UserSession:
        pass

    @abstractmethod
    async def get_by_jti(self, jti: str) -> UserSession | None:
        pass

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> list[UserSession]:
        pass

    @abstractmethod
    async def revoke(self, jti: str) -> bool:
        pass

    @abstractmethod
    async def delete_expired(self, before: datetime) -> int:
        pass

    @abstractmethod
    async def delete_all_user_sessions(self, user_id: UUID) -> bool:
        pass
