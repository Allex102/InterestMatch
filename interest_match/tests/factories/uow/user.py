from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock

from interest_match.src.application.interfaces.uow import (
    UnitOfWorkUser,
)

from interest_match.tests.factories.mockes import (
    UserRepositoryMockFactory,
    UserSessionRepositoryMockFactory,
    CountryRepositoryMockFactory,
    CityRepositoryMockFactory,
)


class UnitOfWorkFactory:
    """
    Factory for UnitOfWork mocks.

    Creates fully configured async context manager:

        async with uow:
            await uow.user_repo.get_by_id()

    """

    @staticmethod
    def create(
        *,
        user_repo=None,
        session_repo=None,
        country_repo=None,
        city_repo=None,
        phone_code_repo=None,
        **overrides,
    ) -> MagicMock:

        uow = MagicMock(spec=UnitOfWorkUser)

        #
        # async context manager
        #

        uow.__aenter__ = AsyncMock(return_value=uow)

        uow.__aexit__ = AsyncMock(return_value=None)

        #
        # transaction
        #

        uow.commit = AsyncMock()

        uow.rollback = AsyncMock()

        #
        # repositories
        #

        uow.user_repo = user_repo or UserRepositoryMockFactory.create()

        uow.session_repo = session_repo or UserSessionRepositoryMockFactory.create()

        uow.country_repo = country_repo or CountryRepositoryMockFactory.create()

        uow.city_repo = city_repo or CityRepositoryMockFactory.create()

        uow.phone_code_repo = phone_code_repo or MagicMock()

        #
        # custom overrides
        #

        for key, value in overrides.items():
            setattr(uow, key, value)

        return uow
