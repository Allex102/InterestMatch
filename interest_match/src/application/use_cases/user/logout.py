from interest_match.src.application.exceptions import (
    LoginException,
    InvalidTokenException,
)
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.application.interfaces.services.token import TokenInterface
from interest_match.src.application.dto.user import LogoutRequestDTO
from interest_match.src.domain.value_objects.user import TokenType


class LogoutUseCase:
    def __init__(
        self,
        uow: UnitOfWorkUser,
        token_service: TokenInterface,
    ):
        self.uow = uow
        self.token_service = token_service

    async def execute(self, request: LogoutRequestDTO) -> None:
        try:
            payload = self.token_service.decode(request.refresh_token)
        except Exception:
            raise InvalidTokenException("Invalid refresh token")

        async with self.uow:
            session = await self.uow.session_repo.get_by_jti(payload.jti)
            if not session:
                raise LoginException("Session not found")

            if session.revoked_at:
                raise LoginException("Session already revoked")

            user_id_matches = session.user_id == payload.sub
            if not user_id_matches:
                raise LoginException("Session does not belong to this entities")

            if payload.type != TokenType.refresh:
                raise InvalidTokenException("Token is not refresh token")

            success = await self.uow.session_repo.revoke(payload.jti)
            if not success:
                raise LoginException("Session not found")
            await self.uow.commit()
