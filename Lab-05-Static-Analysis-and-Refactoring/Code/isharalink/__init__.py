"""IsharaLink (CLI edition) - refactored package from Lab 5."""
from .accounts import AuthService, Contact, User, UserRole
from .errors import (
    AuthError,
    CameraError,
    DictionaryError,
    IsharaLinkError,
    NetworkError,
    RecognitionError,
)
from .logging_utils import EventLogger
from .messaging import ChatClient, ChatServer, ChatSession, Message, MessageSource, MessageStatus
from .recognition import (
    CameraFeed,
    DraftBuffer,
    LandmarkExtractor,
    LandmarkFrame,
    Prediction,
    SignClassifier,
    SignRecognitionEngine,
)
from .translation import (
    PlaybackPlan,
    SignDictionary,
    SignEntry,
    SignTranslator,
    TextTokenizer,
    VideoPlayer,
)

__all__ = [
    "AuthError",
    "AuthService",
    "CameraError",
    "CameraFeed",
    "ChatClient",
    "ChatServer",
    "ChatSession",
    "Contact",
    "DictionaryError",
    "DraftBuffer",
    "EventLogger",
    "IsharaLinkError",
    "LandmarkExtractor",
    "LandmarkFrame",
    "Message",
    "MessageSource",
    "MessageStatus",
    "NetworkError",
    "PlaybackPlan",
    "Prediction",
    "RecognitionError",
    "SignClassifier",
    "SignDictionary",
    "SignEntry",
    "SignRecognitionEngine",
    "SignTranslator",
    "TextTokenizer",
    "User",
    "UserRole",
    "VideoPlayer",
]
