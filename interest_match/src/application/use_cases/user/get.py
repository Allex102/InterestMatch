from uuid import UUID

from interest_match.src.application.exceptions import UserNotFoundException
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.application.dto.user.response import UserResponseDTO
from interest_match.src.application.mappers.user import UserMapper


class GetProfileUseCase:
    def __init__(self, uow: UnitOfWorkUser):
        self.uow = uow

    async def execute(self, user_id: UUID) -> UserResponseDTO:
        async with self.uow:
            user = await self.uow.user_repo.get_by_id(user_id)

            if not user:
                raise UserNotFoundException("User not found")

        return UserMapper.to_response(user)
