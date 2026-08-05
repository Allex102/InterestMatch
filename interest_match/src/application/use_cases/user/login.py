from interest_match.src.application.dto.user import LoginRequestDTO, LoginResponseDTO
from interest_match.src.application.exceptions import LoginException
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)
from interest_match.src.application.interfaces.services.token import TokenInterface
from interest_match.src.domain.models.user.session import UserSession
from interest_match.src.domain.value_objects.user import Email, Phone
from uuid import uuid4


class LoginUseCase:
    def __init__(
        self,
        uow: UnitOfWorkUser,
        password_hasher: PasswordHasherInterface,
        token_service: TokenInterface,
    ):
        self.uow = uow
        self.password_hasher = password_hasher
        self.token_service = token_service

    async def execute(self, request: LoginRequestDTO) -> LoginResponseDTO:
        if Email.is_valid(request.login):
            login = await self.uow.user_repo.get_by_email(request.login)
        elif Phone.is_valid(request.login):
            login = await self.uow.user_repo.get_by_phone(request.login)
        else:
            raise LoginException("Login must be a valid email or phone number")

        async with self.uow:
            user_repo = self.uow.user_repo

            user = await user_repo.get_by_email_or_phone(login)
            if not user:
                raise LoginException("Invalid credentials")

            is_valid = await self.password_hasher.verify(
                request.password, user.password_hash
            )
            if not is_valid:
                raise LoginException("Invalid credentials")

            if not user.is_active:
                raise LoginException("User is not active")

            access_payload = self.token_service.create_access_token(user.id)
            refresh_payload = self.token_service.create_refresh_token(user.id)

            access_token = self.token_service.encode(access_payload)
            refresh_token = self.token_service.encode(refresh_payload)

            await self.uow.session_repo.create(
                UserSession(
                    id=uuid4(),
                    user_id=user.id,
                    jti=refresh_payload.jti,
                    refresh_token_hash=await self.password_hasher.hash(refresh_token),
                    expires_at=refresh_payload.exp,
                )
            )
            await self.uow.commit()

        return LoginResponseDTO(
            access_token=access_token,
            refresh_token=refresh_token,
        )
