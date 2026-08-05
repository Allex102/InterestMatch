from abc import ABC, abstractmethod
from types import TracebackType
from typing import Type


class UnitOfWorkUser(ABC):
    @abstractmethod
    async def __aenter__(self):
        pass

    @abstractmethod
    async def __aexit__(
        self,
        exc_type: Type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        pass

    @abstractmethod
    async def commit(self) -> None:
        pass

    @abstractmethod
    async def rollback(self) -> None:
        pass

    @property
    @abstractmethod
    def user_repo(self):
        pass

    @property
    @abstractmethod
    def session_repo(self):
        pass

    @property
    @abstractmethod
    def country_repo(self):
        pass

    @property
    @abstractmethod
    def city_repo(self):
        pass

    @property
    @abstractmethod
    def phone_code_repo(self):
        pass
