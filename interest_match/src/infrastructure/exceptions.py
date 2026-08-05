from interest_match.src.domain.exceptions import CoreException


class InvalidTokenException(CoreException):
    code = "INVALID_TOKEN"
    status_code = 401
