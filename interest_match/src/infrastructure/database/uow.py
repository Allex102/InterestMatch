from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.infrastructure.database.engine import async_session


class SQLAlchemyUnitOfWorkUser(UnitOfWorkUser):
    def __init__(self, session_factory=async_session):
        self._session_factory = session_factory
        self._session = None

        self._user_repo = None
        self._session_repo = None
        self._country_repo = None
        self._city_repo = None
        self._phone_code_repo = None

    @property
    def user_repo(self):
        if self._user_repo is None:
            from interest_match.src.infrastructure.database.repositories.user.user import (
                UserSQLRepository,
            )

            self._user_repo = UserSQLRepository(self.session)
        return self._user_repo

    @property
    def session_repo(self):
        if self._session_repo is None:
            from interest_match.src.infrastructure.database.repositories.user.session import (
                UserSessionSQLRepository,
            )

            self._session_repo = UserSessionSQLRepository(self.session)
        return self._session_repo

    @property
    def country_repo(self):
        if self._country_repo is None:
            from interest_match.src.infrastructure.database.repositories.location.country import (
                CountrySQLRepository,
            )

            self._country_repo = CountrySQLRepository(self.session)
        return self._country_repo

    @property
    def city_repo(self):
        if self._city_repo is None:
            from interest_match.src.infrastructure.database.repositories.location.city import (
                CitySQLRepository,
            )

            self._city_repo = CitySQLRepository(self.session)
        return self._city_repo

    @property
    def phone_code_repo(self):
        if self._phone_code_repo is None:
            from interest_match.src.infrastructure.database.repositories.location.country import (
                PhoneCodeSQLRepository,
            )

            self._phone_code_repo = PhoneCodeSQLRepository(self.session)
        return self._phone_code_repo

    async def __aenter__(self):
        self._session = self._session_factory()

        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        try:
            if exc_type:
                await self.rollback()
            else:
                await self.commit()

        finally:
            await self.close()

    @property
    def session(self):
        if self._session is None:
            raise RuntimeError("UoW not started")
        return self._session

    async def commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def flush(self):
        await self.session.flush()

    async def close(self):
        await self.session.close()
        self._session = None
