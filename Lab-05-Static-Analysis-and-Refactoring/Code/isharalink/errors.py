"""Custom exception hierarchy for IsharaLink."""


class IsharaLinkError(Exception):
    """Base exception for all IsharaLink domain errors."""


class AuthError(IsharaLinkError):
    """Raised when registration, login, or account validation fails."""


class NetworkError(IsharaLinkError):
    """Raised when the simulated chat server is unreachable or disconnected."""


class CameraError(IsharaLinkError):
    """Raised when the camera device is closed or missing its replay source."""


class RecognitionError(IsharaLinkError):
    """Raised when gesture extraction or classification fails."""


class DictionaryError(IsharaLinkError):
    """Raised when sign dictionary storage or lookup fails."""
