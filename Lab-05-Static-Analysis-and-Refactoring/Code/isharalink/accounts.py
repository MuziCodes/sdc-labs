"""Accounts: UserRole, Contact, User and AuthService  (UR-01 account / login, Risk 9 privacy)."""
from __future__ import annotations

import csv
import hashlib
import hmac
import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Callable, ClassVar, Optional, Union

from .config import DATETIME_FORMAT
from .errors import AuthError

MAX_DISPLAY_NAME_LENGTH = 40


class UserRole(Enum):
    """Which side of the conversation a user is on.

    Format  : member name == value, upper-case string
    Example : ``UserRole("DEAF") is UserRole.DEAF``  ->  True
    """
    DEAF = "DEAF"          # signs into the camera, watches sign clips
    HEARING = "HEARING"    # types text, reads text


@dataclass(frozen=True)
class Contact:
    """Optional contact profile fields for a registered user."""
    email: str = ""
    city: str = ""


@dataclass
class User:  # pylint: disable=too-many-instance-attributes
    """A registered IsharaLink account.

    Parameter -> Datatype | Format | Example
        user_id       -> int                | positive, unique             | 1
        username      -> str                | ^[a-z0-9_]{3,20}$            | "ayesha_k"
        display_name  -> str                | free text, <= 40 chars       | "Ayesha Khan"
        role          -> UserRole           | DEAF or HEARING              | UserRole.DEAF
        password_hash -> str                | pbkdf2_sha256$iters$salt$dig | "pbkdf2_sha256$..."
        email         -> str                | name@domain                  | "ayesha@example.com"
        city          -> str                | free text                    | "Karachi"
        created_at    -> datetime           | CSV: YYYY-MM-DD HH:MM:SS     | datetime(2026, 9, 3)
        last_login    -> Optional[datetime] | same as above, empty = never | None
        is_active     -> bool               | CSV: "1" / "0"               | True
        is_online     -> bool               | runtime only, never saved    | False
    """
    user_id: int
    username: str
    display_name: str
    role: UserRole
    password_hash: str
    email: str = ""
    city: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    is_active: bool = True
    is_online: bool = False

    PBKDF2_ITERATIONS: ClassVar[int] = 120_000
    CSV_FIELDS: ClassVar[tuple[str, ...]] = (
        "user_id", "username", "display_name", "role", "email",
        "password_hash", "city", "created_at", "last_login", "is_active",
    )

    # ------------------------------------------------------------------ password handling
    @staticmethod
    def hash_password(plain: str, salt: Optional[bytes] = None,
                      iterations: int = 120_000) -> str:
        """Salted PBKDF2-HMAC-SHA256 hash (stdlib stand-in for bcrypt, Risk 9).

        Parameters
            plain      -> str             | >= 8 chars enforced by AuthService | "Ishara@2026"
            salt       -> Optional[bytes] | 16 random bytes; None = generate   | bytes(16)
            iterations -> int             | work factor                        | 120_000
        Returns
            str -> "pbkdf2_sha256$<iterations>$<salt hex>$<hash hex>"

        >>> h = User.hash_password("Ishara@2026", salt=bytes(16))
        >>> h.split("$")[:3]
        ['pbkdf2_sha256', '120000', '00000000000000000000000000000000']
        """
        salt = secrets.token_bytes(16) if salt is None else salt
        digest = hashlib.pbkdf2_hmac("sha256", plain.encode("utf-8"), salt, iterations)
        return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"

    def verify_password(self, plain: str) -> bool:
        """Check a typed password against the stored hash (constant-time compare).

        Parameters
            plain -> str | the password the person typed | "Ishara@2026"
        Returns
            bool -> True if it matches, otherwise False

        >>> hashed = User.hash_password("Ishara@2026")
        >>> u = User(1, "ayesha_k", "Ayesha Khan", UserRole.DEAF, hashed)
        >>> u.verify_password("Ishara@2026"), u.verify_password("wrong-pass")
        (True, False)
        """
        try:
            scheme, iterations, salt_hex, _ = self.password_hash.split("$")
            if scheme != "pbkdf2_sha256":
                return False
            candidate = User.hash_password(plain, bytes.fromhex(salt_hex), int(iterations))
        except ValueError:
            return False
        return hmac.compare_digest(candidate, self.password_hash)

    # ------------------------------------------------------------------ persistence helpers
    @classmethod
    def from_row(cls, row: dict[str, str]) -> "User":
        """Build a User from one ``users.csv`` row.

        Parameters
            row -> dict[str, str] | keys = CSV_FIELDS, all values are text | see example
        Returns
            User -> e.g. User(user_id=1, username='ayesha_k', ..., role=<UserRole.DEAF>)

        >>> row = {"user_id": "1", "username": "ayesha_k", "display_name": "Ayesha Khan",
        ...        "role": "DEAF", "email": "a@example.com", "password_hash": "x",
        ...        "city": "Karachi", "created_at": "2026-09-03 11:20:05",
        ...        "last_login": "", "is_active": "1"}
        >>> u = User.from_row(row)
        >>> (u.user_id, u.role.name, u.last_login, u.is_active)
        (1, 'DEAF', None, True)
        """
        last = row.get("last_login", "")
        return cls(
            user_id=int(row["user_id"]),
            username=row["username"],
            display_name=row["display_name"],
            role=UserRole(row["role"]),
            password_hash=row["password_hash"],
            email=row.get("email", ""),
            city=row.get("city", ""),
            created_at=datetime.strptime(row["created_at"], DATETIME_FORMAT),
            last_login=datetime.strptime(last, DATETIME_FORMAT) if last else None,
            is_active=row.get("is_active", "1") == "1",
        )

    def to_row(self) -> dict[str, str]:
        """Inverse of :meth:`from_row`.

        Returns
            dict[str, str] -> {"user_id": "1", "role": "DEAF", ...}

        >>> u = User(1, "ayesha_k", "Ayesha Khan", UserRole.DEAF, "x",
        ...          created_at=datetime(2026, 9, 3, 11, 20, 5))
        >>> r = u.to_row(); (r["role"], r["created_at"], r["last_login"], r["is_active"])
        ('DEAF', '2026-09-03 11:20:05', '', '1')
        """
        return {
            "user_id": str(self.user_id), "username": self.username,
            "display_name": self.display_name, "role": self.role.value, "email": self.email,
            "password_hash": self.password_hash, "city": self.city,
            "created_at": self.created_at.strftime(DATETIME_FORMAT),
            "last_login": self.last_login.strftime(DATETIME_FORMAT) if self.last_login else "",
            "is_active": "1" if self.is_active else "0",
        }

    @property
    def needs_camera(self) -> bool:
        """Only DEAF users sign into the webcam; hearing users never need one (Scenario 2).

        Returns
            bool -> True for DEAF, False for HEARING

        >>> User(2, "hamza_s", "Hamza Siddiqui", UserRole.HEARING, "x").needs_camera
        False
        """
        return self.role is UserRole.DEAF

    def __str__(self) -> str:
        """Returns str, e.g. ``'Ayesha Khan (@ayesha_k, DEAF)'``."""
        return f"{self.display_name} (@{self.username}, {self.role.value})"


class AuthService:
    """Registers accounts and manages login sessions (UR-01).

    Parameter -> Datatype | Format | Example
        csv_path -> Optional[Path|str]     | users.csv with User.CSV_FIELDS; None = empty
        clock    -> Callable[[], datetime] | returns "now"; injectable for tests
    """

    USERNAME_PATTERN = re.compile(r"^[a-z0-9_]{3,20}$")
    MIN_PASSWORD_LENGTH = 8
    MAX_FAILED_ATTEMPTS = 5

    def __init__(self, csv_path: Optional[Union[Path, str]] = None,
                 clock: Callable[[], datetime] = datetime.now) -> None:
        self._users: dict[str, User] = {}
        self._failed: dict[str, int] = {}
        self._clock = clock
        self.csv_path = Path(csv_path) if csv_path else None
        if self.csv_path and self.csv_path.exists():
            self.load_users(self.csv_path)

    def load_users(self, csv_path: Union[Path, str]) -> int:
        """Replace the in-memory accounts with the rows of a CSV file.

        Parameters
            csv_path -> Path|str | existing users.csv | "data/users.csv"
        Returns
            int -> number of users loaded, e.g. 24
        """
        with open(csv_path, newline="", encoding="utf-8") as fh:
            self._users = {u.username: u for u in map(User.from_row, csv.DictReader(fh))}
        return len(self._users)

    def save_users(self, csv_path: Optional[Union[Path, str]] = None) -> int:
        """Write all accounts back to CSV (``is_online`` is not stored).

        Parameters
            csv_path -> Optional[Path|str] | target; None = path given to __init__
        Returns
            int -> number of rows written, e.g. 24
        """
        target = Path(csv_path) if csv_path else self.csv_path
        if target is None:
            raise ValueError("no csv_path given")
        with open(target, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=User.CSV_FIELDS)
            writer.writeheader()
            for user in sorted(self._users.values(), key=lambda u: u.user_id):
                writer.writerow(user.to_row())
        return len(self._users)

    def _validate_new_account(self, username: str, password: str) -> None:
        """Validate username format, uniqueness, and password length."""
        if not self.USERNAME_PATTERN.match(username):
            raise AuthError("username must be 3-20 characters: lower-case letters, digits or _")
        if username in self._users:
            raise AuthError(f"username '{username}' is already taken")
        if len(password) < self.MIN_PASSWORD_LENGTH:
            raise AuthError(f"password must be at least {self.MIN_PASSWORD_LENGTH} characters")

    def register(self, username: str, password: str, role: UserRole,
                 display_name: str = "", contact: Optional[Contact] = None) -> User:
        """Create a new account.

        Parameters
            username     -> str               | ^[a-z0-9_]{3,20}$, unique | "ayesha_k"
            password     -> str               | at least 8 characters     | "Ishara@2026"
            role         -> UserRole          | DEAF or HEARING           | UserRole.DEAF
            display_name -> str               | <= 40 chars               | "Ayesha Khan"
            contact      -> Optional[Contact] | optional email and city   | Contact()
        Returns
            User -> the stored account, e.g. User(user_id=1, username='ayesha_k', ...)
        Raises
            AuthError -> bad username, short password or username already taken

        >>> auth = AuthService()
        >>> u = auth.register("ayesha_k", "Ishara@2026", UserRole.DEAF, "Ayesha Khan")
        >>> (u.user_id, u.username, u.role.name, u.is_online)
        (1, 'ayesha_k', 'DEAF', False)
        >>> auth.register("ayesha_k", "Ishara@2026", UserRole.DEAF)
        Traceback (most recent call last):
        ...
        isharalink.errors.AuthError: username 'ayesha_k' is already taken
        """
        self._validate_new_account(username, password)
        details = contact or Contact()
        user = User(
            user_id=max((known.user_id for known in self._users.values()), default=0) + 1,
            username=username,
            display_name=(display_name or username)[:MAX_DISPLAY_NAME_LENGTH],
            role=role,
            password_hash=User.hash_password(password),
            email=details.email,
            city=details.city,
            created_at=self._clock(),
        )
        self._users[username] = user
        return user

    def login(self, username: str, password: str) -> User:
        """Authenticate and mark the user online.

        Parameters
            username -> str | existing username   | "ayesha_k"
            password -> str | plain-text password | "Ishara@2026"
        Returns
            User -> the same object with is_online=True and last_login set
        Raises
            AuthError -> unknown user / wrong password / disabled account / locked (5 failures)

        >>> auth = AuthService(); _ = auth.register("ayesha_k", "Ishara@2026", UserRole.DEAF)
        >>> auth.login("ayesha_k", "Ishara@2026").is_online
        True
        >>> auth.login("ayesha_k", "nope-nope")
        Traceback (most recent call last):
        ...
        isharalink.errors.AuthError: invalid username or password
        """
        user = self._users.get(username)
        if self._failed.get(username, 0) >= self.MAX_FAILED_ATTEMPTS:
            raise AuthError("account temporarily locked after too many failed attempts")
        if user is None or not user.verify_password(password):
            self._failed[username] = self._failed.get(username, 0) + 1
            raise AuthError("invalid username or password")     # same text: do not reveal which
        if not user.is_active:
            raise AuthError("this account has been disabled")
        self._failed.pop(username, None)
        user.is_online = True
        user.last_login = self._clock()
        return user

    def logout(self, username: str) -> bool:
        """Mark a user offline.

        Parameters
            username -> str | any username | "ayesha_k"
        Returns
            bool -> True if the user existed and was online, else False

        >>> auth = AuthService(); _ = auth.register("ayesha_k", "Ishara@2026", UserRole.DEAF)
        >>> _ = auth.login("ayesha_k", "Ishara@2026")
        >>> auth.logout("ayesha_k"), auth.logout("ayesha_k")
        (True, False)
        """
        user = self._users.get(username)
        if user is None or not user.is_online:
            return False
        user.is_online = False
        return True

    def get_user(self, username: str) -> Optional[User]:
        """Look an account up by username.

        Parameters
            username -> str | any text | "ayesha_k"
        Returns
            Optional[User] -> the account, or None if unknown

        >>> AuthService().get_user("nobody") is None
        True
        """
        return self._users.get(username)

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Look an account up by numeric id.

        Parameters
            user_id -> int | positive | 1
        Returns
            Optional[User] -> the account, or None if unknown
        """
        return next((u for u in self._users.values() if u.user_id == user_id), None)

    def online_users(self) -> list[User]:
        """All users currently logged in.

        Returns
            list[User] -> sorted by user_id, e.g. [User(user_id=1, ...), User(user_id=11, ...)]
        """
        return sorted((u for u in self._users.values() if u.is_online), key=lambda u: u.user_id)
