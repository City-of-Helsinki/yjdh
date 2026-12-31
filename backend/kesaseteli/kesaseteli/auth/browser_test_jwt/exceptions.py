from rest_framework import status


class BrowserTestJwtAuthError(Exception):
    """Base error for browser-test JWT authentication failures."""

    status_code: int = status.HTTP_400_BAD_REQUEST

    def __init__(self, detail: str, status_code: int | None = None) -> None:
        super().__init__(detail)
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code


class BrowserTestJwtDisabledError(BrowserTestJwtAuthError):
    status_code = status.HTTP_404_NOT_FOUND


class BrowserTestJwtInvalidTokenError(BrowserTestJwtAuthError):
    status_code = status.HTTP_401_UNAUTHORIZED


class BrowserTestJwtRoleError(BrowserTestJwtAuthError):
    status_code = status.HTTP_400_BAD_REQUEST
