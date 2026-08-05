from uuid import UUID

from interest_match.src.application.exceptions import UserDeactivatedException
from interest_match.src.application.interfaces.uow import UnitOfWorkUser


class DeactivateUserUseCase:
    def __init__(self, uow: UnitOfWorkUser):
        self.uow = uow

    async def execute(self, user_id: UUID) -> None:
        async with self.uow as uow:
            user = await uow.user_repo.deactivate(user_id)
            if not user:
                raise UserDeactivatedException("User not found or already deactivated")
            await self.uow.commit()
