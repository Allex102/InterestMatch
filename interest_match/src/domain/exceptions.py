class CoreException(Exception):
    code: str = "error"
    status_code: int = 500

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


# ── City ──────────────────────────
class InvalidTimezoneException(CoreException):
    code = "INVALID_TIMEZONE"
    status_code = 400


class InvalidCoordinatesException(CoreException):
    code = "INVALID_COORDINATES"
    status_code = 400


# ── User ──────────────────────────
class InvalidEmailException(CoreException):
    code = "INVALID_EMAIL"
    status_code = 400


class InvalidPhoneException(CoreException):
    code = "INVALID_PHONE"
    status_code = 400


class PasswordStrengthException(CoreException):
    code = "PASSWORD_STRENGTH_ERROR"
    status_code = 400


class InvalidAgeException(CoreException):
    code = "INVALID_AGE"
    status_code = 400
