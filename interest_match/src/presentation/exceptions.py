from starlette import status

from interest_match.src.domain.exceptions import CoreException


class InvalidTokenException(CoreException):
    code: str = "INVALID_TOKEN"
    status_code = status.HTTP_401_UNAUTHORIZED
