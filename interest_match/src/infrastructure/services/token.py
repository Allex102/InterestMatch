from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from jose import jwt

from interest_match.src.application.interfaces.services.token import (
    TokenInterface,
    TokenPayload,
)
from interest_match.src.infrastructure.exceptions import InvalidTokenException
from interest_match.src.config.base import JWTSettings
from interest_match.src.domain.value_objects.user import TokenType


class TokenService(TokenInterface):
    def __init__(self, settings: JWTSettings):
        self.settings = settings

    def _create_token(self, user_id: UUID, token_type: TokenType) -> TokenPayload:
        exp = datetime.now(timezone.utc) + self._expires_delta(token_type)
        jti = str(uuid4())

        return TokenPayload(
            sub=user_id,
            jti=jti,
            exp=exp,
            type=token_type,
        )

    @staticmethod
    def _expires_delta(token_type: TokenType) -> timedelta:
        if token_type == TokenType.refresh:
            return timedelta(days=7)
        return timedelta(minutes=30)

    def create_access_token(self, user_id: UUID) -> TokenPayload:
        return self._create_token(user_id, TokenType.access)

    def create_refresh_token(self, user_id: UUID) -> TokenPayload:
        return self._create_token(user_id, TokenType.refresh)

    def encode(self, payload: TokenPayload) -> str:
        return jwt.encode(
            {
                "sub": str(payload.sub),
                "jti": payload.jti,
                "exp": payload.exp,
                "type": payload.type,
            },
            self.settings.JWT_SECRET_KEY,
            algorithm=self.settings.JWT_ALGORITHM,
        )

    def decode(self, token: str) -> TokenPayload:
        payload = jwt.decode(
            token,
            self.settings.JWT_SECRET_KEY,
            algorithms=[self.settings.JWT_ALGORITHM],
        )

        return TokenPayload(
            sub=UUID(payload["sub"]),
            jti=payload["jti"],
            exp=payload["exp"],
            type=TokenType(payload["type"]),
        )

    async def verify_and_refresh(self, refresh_token: str) -> TokenPayload:
        payload = self.decode(refresh_token)

        if payload.type != TokenType.refresh:
            raise InvalidTokenException("Token is not a refresh token")

        return payload
