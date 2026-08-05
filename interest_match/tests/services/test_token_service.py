from datetime import datetime, timezone, timedelta
from uuid import uuid4

import pytest

from interest_match.src.application.interfaces.services.token import TokenPayload
from interest_match.src.config.base import JWTSettings
from interest_match.src.domain.value_objects.user import TokenType
from interest_match.src.infrastructure.services.token import TokenService
from interest_match.src.infrastructure.exceptions import InvalidTokenException


@pytest.fixture
def jwt_settings():
    return JWTSettings(
        JWT_SECRET_KEY="test_secret_key",
        JWT_ALGORITHM="HS256",
        JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30,
        JWT_REFRESH_TOKEN_EXPIRE_DAYS=7,
    )


@pytest.fixture
def token_service(jwt_settings):
    return TokenService(jwt_settings)


@pytest.fixture
def user_id():
    return uuid4()


class TestCreateAccessToken:
    def test_returns_valid_payload(self, token_service, user_id):
        payload = token_service.create_access_token(user_id)

        assert payload.sub == user_id
        assert payload.type == TokenType.access
        assert payload.jti is not None
        exp = (
            payload.exp
            if isinstance(payload.exp, datetime)
            else datetime.fromtimestamp(payload.exp, tz=timezone.utc)
        )
        assert exp > datetime.now(timezone.utc)

    def test_exp_is_30_minutes_ahead(self, token_service, user_id):
        payload = token_service.create_access_token(user_id)

        exp = (
            payload.exp
            if isinstance(payload.exp, datetime)
            else datetime.fromtimestamp(payload.exp, tz=timezone.utc)
        )
        expected_exp = datetime.now(timezone.utc) + timedelta(minutes=30)
        assert abs((exp - expected_exp).total_seconds()) < 2

    def test_jti_is_unique(self, token_service, user_id):
        payload1 = token_service.create_access_token(user_id)
        payload2 = token_service.create_access_token(user_id)

        assert payload1.jti != payload2.jti

    def test_different_users_different_sub(self, token_service):
        user1 = uuid4()
        user2 = uuid4()

        payload1 = token_service.create_access_token(user1)
        payload2 = token_service.create_access_token(user2)

        assert payload1.sub == user1
        assert payload2.sub == user2


class TestCreateRefreshToken:
    def test_returns_valid_payload(self, token_service, user_id):
        payload = token_service.create_refresh_token(user_id)

        assert payload.sub == user_id
        assert payload.type == TokenType.refresh
        assert payload.jti is not None
        exp = (
            payload.exp
            if isinstance(payload.exp, datetime)
            else datetime.fromtimestamp(payload.exp, tz=timezone.utc)
        )
        assert exp > datetime.now(timezone.utc)

    def test_exp_is_7_days_ahead(self, token_service, user_id):
        payload = token_service.create_refresh_token(user_id)

        exp = (
            payload.exp
            if isinstance(payload.exp, datetime)
            else datetime.fromtimestamp(payload.exp, tz=timezone.utc)
        )
        expected_exp = datetime.now(timezone.utc) + timedelta(days=7)
        assert abs((exp - expected_exp).total_seconds()) < 2


class TestEncodeDecode:
    def test_encode_returns_string(self, token_service, user_id):
        payload = token_service.create_access_token(user_id)
        token = token_service.encode(payload)

        assert isinstance(token, str)

    def test_roundtrip_access_token(self, token_service, user_id):
        payload = token_service.create_access_token(user_id)
        token = token_service.encode(payload)
        decoded = token_service.decode(token)

        assert decoded.sub == user_id
        assert decoded.type == TokenType.access
        assert decoded.jti == payload.jti

    def test_roundtrip_refresh_token(self, token_service, user_id):
        payload = token_service.create_refresh_token(user_id)
        token = token_service.encode(payload)
        decoded = token_service.decode(token)

        assert decoded.sub == user_id
        assert decoded.type == TokenType.refresh
        assert decoded.jti == payload.jti


class TestDecode:
    def test_invalid_token_raises_error(self, token_service):
        with pytest.raises(Exception):
            token_service.decode("invalid.token.here")

    def test_expired_token_raises_error(self, jwt_settings):
        service = TokenService(jwt_settings)

        payload = TokenPayload(
            sub=uuid4(),
            jti="test-jti",
            exp=int(datetime.now(timezone.utc).timestamp()) - 100,
            type=TokenType.access,
        )
        token = service.encode(payload)

        with pytest.raises(Exception):
            service.decode(token)


class TestVerifyAndRefresh:
    async def test_verify_and_refresh_success(self, token_service, user_id):
        payload = token_service.create_refresh_token(user_id)
        token = token_service.encode(payload)
        decoded = await token_service.verify_and_refresh(token)

        assert decoded.sub == user_id
        assert decoded.type == TokenType.refresh

    async def test_access_token_raises_error(self, token_service, user_id):
        payload = token_service.create_access_token(user_id)
        token = token_service.encode(payload)

        with pytest.raises(InvalidTokenException, match="Token is not a refresh token"):
            await token_service.verify_and_refresh(token)
