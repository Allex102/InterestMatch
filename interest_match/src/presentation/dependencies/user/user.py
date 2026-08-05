from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError

from interest_match.src.application.exceptions import UserNotFoundException
from interest_match.src.application.interfaces.uow import UnitOfWorkUser
from interest_match.src.application.interfaces.services.password_hasher import (
    PasswordHasherInterface,
)
from interest_match.src.application.interfaces.services.token import TokenInterface
from interest_match.src.domain.value_objects.user import TokenType
from interest_match.src.domain.services.user.age import AgeService
from interest_match.src.infrastructure.database.uow import SQLAlchemyUnitOfWorkUser
from interest_match.src.infrastructure.services.password import PasswordService
from interest_match.src.infrastructure.services.token import TokenService
from interest_match.src.presentation.exceptions import InvalidTokenException
from interest_match.src.application.dto.user.response import UserResponseDTO
from interest_match.src.config.base import jwt_settings

http_bearer = HTTPBearer(auto_error=False)


async def get_token_service() -> TokenService:
    return TokenService(jwt_settings)


async def get_uow() -> UnitOfWorkUser:
    return SQLAlchemyUnitOfWorkUser()


async def get_password_hasher() -> PasswordHasherInterface:
    return PasswordService()


async def get_age_service() -> AgeService:
    return AgeService()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(http_bearer),
    token_service: TokenInterface = Depends(get_token_service),
    uow: UnitOfWorkUser = Depends(get_uow),
) -> UserResponseDTO:
    if credentials is None:
        raise InvalidTokenException(message="Not authenticated")
    try:
        payload = token_service.decode(credentials.credentials)

    except JWTError:
        raise InvalidTokenException(message="Invalid token")

    if payload.type != TokenType.access:
        raise InvalidTokenException(message="Invalid token type")

    async with uow:
        user = await uow.user_repo.get_by_id(payload.sub)

        if not user:
            raise UserNotFoundException(message="User not found")

        return user
