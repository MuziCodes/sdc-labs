"""Shared configuration constants for IsharaLink."""
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "lab 3 datasets"
LANDMARKS_CSV = DATA_DIR / "landmark_samples.csv"
SIGN_DICTIONARY_CSV = DATA_DIR / "sign_dictionary.csv"
USERS_CSV = DATA_DIR / "users.csv"

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
MAX_MESSAGE_LENGTH = 500
CONFIDENCE_THRESHOLD = 0.6
FEATURES_PER_FRAME = 63
LATENCY_TARGET_MS = 200.0
MIN_BRIGHTNESS = 60.0
TARGET_CAMERA_FPS = 30
