"""Messaging: Message, ChatSession, ChatServer, ChatClient  (FR-03, UR-01, Risk 8).

For the CLI lab the WebSocket layer is simulated in-process: ``ChatServer`` plays the
cloud server (user registry + 1-to-1 routing) and each ``ChatClient`` is one logged-in
user's connection.  Only *text* travels between them, exactly like the real design.
"""
from __future__ import annotations

import csv
import random
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Callable, Optional, Union

from .accounts import User
from .config import DATETIME_FORMAT, MAX_MESSAGE_LENGTH
from .errors import NetworkError
from .logging_utils import EventLogger

MIN_LATENCY_MS = 20.0
LATENCY_JITTER_RATIO = 0.25


class MessageSource(Enum):
    """How the text was produced.  Format: upper-case string.  Example: MessageSource.SIGN"""
    SIGN = "SIGN"      # recognised from the webcam, confirmed by the signer (UR-03)
    TYPED = "TYPED"    # typed on the keyboard


class MessageStatus(Enum):
    """Delivery state.  Format: upper-case string.  Example: MessageStatus.DELIVERED"""
    SENT = "SENT"                # accepted by the server, receiver offline (queued)
    DELIVERED = "DELIVERED"      # reached the receiver's connection
    READ = "READ"                # receiver's client fetched it
    FAILED = "FAILED"            # dropped / server down after all retries


@dataclass
class Message:  # pylint: disable=too-many-instance-attributes
    """One chat bubble.

    Parameter -> Datatype | Format | Example
        message_id   -> int                | unique, positive             | 101
        session_id   -> int                | id of the owning ChatSession | 7
        sender_id    -> int                | User.user_id                 | 1
        receiver_id  -> int                | User.user_id                 | 11
        content      -> str                | 1-500 chars, plain text      | "hello"
        source       -> MessageSource      | SIGN or TYPED                | MessageSource.SIGN
        status       -> MessageStatus      | see enum                     | MessageStatus.SENT
        sent_at      -> datetime           | CSV: YYYY-MM-DD HH:MM:SS     | datetime(2026, 10, 6)
        delivered_at -> Optional[datetime] | same format, None = pending  | None
        confidence   -> Optional[float]    | 0.0-1.0, only for SIGN       | 0.93
    """
    message_id: int
    session_id: int
    sender_id: int
    receiver_id: int
    content: str
    source: MessageSource = MessageSource.TYPED
    status: MessageStatus = MessageStatus.SENT
    sent_at: datetime = field(default_factory=datetime.now)
    delivered_at: Optional[datetime] = None
    confidence: Optional[float] = None

    def mark_delivered(self, at: Optional[datetime] = None) -> None:
        """Set status DELIVERED and stamp the delivery time.

        Parameters
            at -> Optional[datetime] | None = now | datetime(2026, 10, 6, 14, 32, 6)
        Returns
            None

        >>> m = Message(1, 1, 1, 2, "hello", sent_at=datetime(2026, 10, 6, 14, 32, 5))
        >>> m.mark_delivered(datetime(2026, 10, 6, 14, 32, 6)); m.status.name
        'DELIVERED'
        """
        self.status = MessageStatus.DELIVERED
        self.delivered_at = at or datetime.now()

    def mark_read(self) -> None:
        """Set status READ.  Returns None.

        >>> m = Message(1, 1, 1, 2, "hi"); m.mark_read(); m.status.name
        'READ'
        """
        self.status = MessageStatus.READ

    @property
    def delivery_ms(self) -> Optional[float]:
        """Network delay in milliseconds (Test #2 requires < 1000).

        Returns
            Optional[float] -> e.g. 1000.0, or None if not delivered yet

        >>> m = Message(1, 1, 1, 2, "hi", sent_at=datetime(2026, 10, 6, 14, 32, 5))
        >>> m.delivery_ms is None
        True
        >>> m.mark_delivered(datetime(2026, 10, 6, 14, 32, 6)); m.delivery_ms
        1000.0
        """
        if self.delivered_at is None:
            return None
        return (self.delivered_at - self.sent_at).total_seconds() * 1000.0

    def format_bubble(self, sender_name: str) -> str:
        """Render the message as one CLI chat line with a timestamp (UI requirement).

        Parameters
            sender_name -> str | display name of the sender | "Ayesha Khan"
        Returns
            str -> "[HH:MM:SS] <name> (sign NN%): <text>"  (typed messages have no tag)

        >>> m = Message(1, 1, 1, 2, "hello how are you", MessageSource.SIGN,
        ...             sent_at=datetime(2026, 10, 6, 14, 32, 5), confidence=0.934)
        >>> m.format_bubble("Ayesha Khan")
        '[14:32:05] Ayesha Khan (sign 93%): hello how are you'
        """
        tag = ""
        if self.source is MessageSource.SIGN:
            if self.confidence is not None:
                tag = f" (sign {self.confidence * 100:.0f}%)"
            else:
                tag = " (sign)"
        flag = "  [FAILED]" if self.status is MessageStatus.FAILED else ""
        return f"[{self.sent_at.strftime('%H:%M:%S')}] {sender_name}{tag}: {self.content}{flag}"

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Message":
        """Build a Message from one ``messages.csv`` row.

        Parameters
            row -> dict[str, str] | keys: message_id, session_id, sender_id, receiver_id, content,
                                    source, status, sent_at, delivered_at, confidence
        Returns
            Message

        >>> m = Message.from_row({"message_id": "5", "session_id": "2", "sender_id": "1",
        ...     "receiver_id": "11", "content": "hello", "source": "SIGN", "status": "READ",
        ...     "sent_at": "2026-10-06 14:32:05", "delivered_at": "", "confidence": "0.91"})
        >>> (m.message_id, m.source.name, m.delivered_at, m.confidence)
        (5, 'SIGN', None, 0.91)
        """
        delivered = row.get("delivered_at", "")
        conf = row.get("confidence", "")
        return cls(
            message_id=int(row["message_id"]), session_id=int(row["session_id"]),
            sender_id=int(row["sender_id"]), receiver_id=int(row["receiver_id"]),
            content=row["content"], source=MessageSource(row["source"]),
            status=MessageStatus(row["status"]),
            sent_at=datetime.strptime(row["sent_at"], DATETIME_FORMAT),
            delivered_at=datetime.strptime(delivered, DATETIME_FORMAT) if delivered else None,
            confidence=float(conf) if conf else None,
        )


@dataclass
class ChatSession:
    """A 1-to-1 conversation between two users; owns its messages (composition).

    Parameter -> Datatype | Format | Example
        session_id -> int                | unique, positive          | 7
        user_a_id  -> int                | User.user_id              | 1
        user_b_id  -> int                | User.user_id, != user_a   | 11
        started_at -> datetime           | YYYY-MM-DD HH:MM:SS       | datetime(2026, 10, 6)
        ended_at   -> Optional[datetime] | None while the chat is open | None
        messages   -> list[Message]      | chronological             | []
    """
    session_id: int
    user_a_id: int
    user_b_id: int
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: Optional[datetime] = None
    messages: list[Message] = field(default_factory=list)

    @property
    def participants(self) -> frozenset[int]:
        """Returns frozenset[int] -> {user_a_id, user_b_id}, e.g. frozenset({1, 11})."""
        return frozenset((self.user_a_id, self.user_b_id))

    @property
    def is_open(self) -> bool:
        """Returns bool -> True while ended_at is None."""
        return self.ended_at is None

    def add_message(self, message: Message) -> Message:
        """Append a message after checking that the sender belongs to this session.

        Parameters
            message -> Message | sender_id must be a participant, session must be open
        Returns
            Message -> the same object (for chaining)
        Raises
            ValueError -> sender is not a participant, or the session is closed

        >>> s = ChatSession(1, 1, 11)
        >>> s.add_message(Message(1, 1, 1, 11, "hello")).content
        'hello'
        >>> s.add_message(Message(2, 1, 99, 11, "intruder"))
        Traceback (most recent call last):
        ...
        ValueError: user 99 is not part of session 1
        """
        if message.sender_id not in self.participants:
            raise ValueError(f"user {message.sender_id} is not part of session {self.session_id}")
        if not self.is_open:
            raise ValueError(f"session {self.session_id} is closed")
        self.messages.append(message)
        return message

    def get_history(self, limit: int = 20) -> list[Message]:
        """Most recent messages, oldest first.

        Parameters
            limit -> int | >= 1 | 5
        Returns
            list[Message] -> at most *limit* items

        >>> s = ChatSession(1, 1, 11)
        >>> for i in range(1, 4): _ = s.add_message(Message(i, 1, 1, 11, f"m{i}"))
        >>> [m.content for m in s.get_history(2)]
        ['m2', 'm3']
        """
        return self.messages[-max(1, limit):]

    def other_participant(self, user_id: int) -> int:
        """The id of the person on the other end.

        Parameters
            user_id -> int | must be a participant | 1
        Returns
            int -> e.g. 11

        >>> ChatSession(1, 1, 11).other_participant(1)
        11
        """
        if user_id not in self.participants:
            raise ValueError(f"user {user_id} is not part of session {self.session_id}")
        return self.user_b_id if user_id == self.user_a_id else self.user_a_id

    def close(self, at: Optional[datetime] = None) -> None:
        """End the conversation.

        Parameters
            at -> Optional[datetime] | None = now | datetime(2026, 10, 6, 15, 0, 0)
        Returns
            None

        >>> s = ChatSession(1, 1, 11); s.close(); s.is_open
        False
        """
        self.ended_at = at or datetime.now()

    def transcript(self, names: dict[int, str]) -> str:
        """Printable conversation.

        Parameters
            names -> dict[int, str] | user_id -> display name | {1: "Ayesha", 11: "Hamza"}
        Returns
            str -> one bubble per line (see Message.format_bubble)

        >>> s = ChatSession(1, 1, 11)
        >>> msg = Message(1, 1, 1, 11, "hello", sent_at=datetime(2026, 10, 6, 9, 0, 0))
        >>> _ = s.add_message(msg)
        >>> s.transcript({1: "Ayesha Khan", 11: "Hamza Siddiqui"})
        '[09:00:00] Ayesha Khan: hello'
        """
        return "\n".join(m.format_bubble(names.get(m.sender_id, f"user{m.sender_id}"))
                         for m in self.messages)


class ChatServer:  # pylint: disable=too-many-instance-attributes
    """Simulated cloud server: user registry, 1-to-1 routing, offline queue (FR-03, Risk 8).

    Parameter -> Datatype | Format | Example
        base_latency_ms -> float                 | mean one-way delay, >= 0   | 150.0
        drop_rate       -> float                 | probability 0.0-1.0        | 0.05
        seed            -> Optional[int]         | RNG seed for repeat runs   | 42
        logger          -> Optional[EventLogger] | where events go            | EventLogger()
        clock           -> Callable[[], datetime]| returns "now"              | datetime.now
    """

    def __init__(self, base_latency_ms: float = 150.0, drop_rate: float = 0.0,
                 seed: Optional[int] = None, logger: Optional[EventLogger] = None,
                 clock: Callable[[], datetime] = datetime.now) -> None:
        self.base_latency_ms = base_latency_ms
        self.drop_rate = drop_rate
        self.is_up = True
        self._rng = random.Random(seed)  # nosec B311
        self._logger = logger
        self._clock = clock
        self._inboxes: dict[int, deque[Message]] = {}
        self._offline: dict[int, deque[Message]] = {}
        self._sessions: dict[frozenset[int], ChatSession] = {}
        self._next_session_id = 1
        self._next_message_id = 1

    def _log(self, level: str, text: str) -> None:
        if self._logger:
            self._logger.log(level, "SERVER", text)

    def set_up(self, is_up: bool) -> None:
        """Simulate server downtime (Risk 8).

        Parameters
            is_up -> bool | False = unreachable | False
        Returns
            None
        """
        self.is_up = is_up
        level = "INFO" if is_up else "ERROR"
        status_text = "server is back online" if is_up else "server went down"
        self._log(level, status_text)

    def connect(self, user: User) -> bool:
        """Register a user's connection and flush messages queued while offline.

        Parameters
            user -> User | a logged-in account | User(...)
        Returns
            bool -> True when connected
        Raises
            NetworkError -> server is down

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(); u = User(1, "ayesha_k", "Ayesha", UserRole.DEAF, "x")
        >>> srv.connect(u), srv.is_online(1)
        (True, True)
        """
        if not self.is_up:
            raise NetworkError("server unreachable")
        inbox = self._inboxes.setdefault(user.user_id, deque())
        queued = self._offline.pop(user.user_id, deque())
        for msg in queued:
            msg.mark_delivered(self._clock())
            inbox.append(msg)
        self._log(
            "INFO",
            f"user {user.username} connected ({len(queued)} queued message(s) delivered)",
        )
        return True

    def disconnect(self, user_id: int) -> None:
        """Drop a user's connection.

        Parameters
            user_id -> int | any id | 1
        Returns
            None
        """
        if self._inboxes.pop(user_id, None) is not None:
            self._log("INFO", f"user id {user_id} disconnected")

    def is_online(self, user_id: int) -> bool:
        """Returns bool -> True if the user has an open connection."""
        return user_id in self._inboxes

    def pending_count(self, user_id: int) -> int:
        """How many messages are waiting in a user's inbox.

        Parameters
            user_id -> int | any id | 11
        Returns
            int -> e.g. 2 (0 if offline or empty)
        """
        return len(self._inboxes.get(user_id, ()))

    def get_or_create_session(self, user_a_id: int, user_b_id: int) -> ChatSession:
        """Find (or open) the single session between two users - 'connect by username' (UR-01).

        Parameters
            user_a_id -> int | User.user_id | 1
            user_b_id -> int | User.user_id, different from user_a_id | 11
        Returns
            ChatSession -> same object for (1, 11) and (11, 1)
        Raises
            ValueError -> a user cannot chat with themselves

        >>> srv = ChatServer()
        >>> srv.get_or_create_session(1, 11) is srv.get_or_create_session(11, 1)
        True
        """
        if user_a_id == user_b_id:
            raise ValueError("cannot open a chat with yourself")
        key = frozenset((user_a_id, user_b_id))
        if key not in self._sessions:
            self._sessions[key] = ChatSession(
                self._next_session_id, user_a_id, user_b_id, self._clock()
            )
            self._next_session_id += 1
        return self._sessions[key]

    def create_message(self, sender_id: int, receiver_id: int, content: str,
                       source: MessageSource = MessageSource.TYPED,
                       confidence: Optional[float] = None) -> Message:
        """Validate text, assign an id and store the message in its session (not yet routed).

        Parameters
            sender_id   -> int             | User.user_id            | 1
            receiver_id -> int             | User.user_id            | 11
            content     -> str             | 1-500 chars after strip | "hello"
            source      -> MessageSource   | SIGN or TYPED           | MessageSource.SIGN
            confidence  -> Optional[float] | 0.0-1.0 for SIGN        | 0.93
        Returns
            Message -> status SENT, e.g. Message(message_id=1, session_id=1, ...)
        Raises
            ValueError -> empty or too long

        >>> srv = ChatServer(); m = srv.create_message(1, 11, "  hello  ")
        >>> (m.message_id, m.session_id, m.content, m.status.name)
        (1, 1, 'hello', 'SENT')
        """
        text = content.strip()
        if not text:
            raise ValueError("message is empty")
        if len(text) > MAX_MESSAGE_LENGTH:
            raise ValueError(f"message longer than {MAX_MESSAGE_LENGTH} characters")
        session = self.get_or_create_session(sender_id, receiver_id)
        msg = Message(self._next_message_id, session.session_id, sender_id, receiver_id, text,
                      source, MessageStatus.SENT, self._clock(), None, confidence)
        self._next_message_id += 1
        return session.add_message(msg)

    def route(self, message: Message) -> Message:
        """One delivery attempt: simulate latency/packet loss and place the message in the
        receiver's inbox (or the offline queue).  Safe to call again after a FAILED result.

        Parameters
            message -> Message | created by create_message | Message(...)
        Returns
            Message -> status DELIVERED (online), SENT (offline) or FAILED (dropped/down)

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(seed=1)
        >>> _ = srv.connect(User(11, "hamza_s", "Hamza", UserRole.HEARING, "x"))
        >>> m = srv.route(srv.create_message(1, 11, "hello"))
        >>> (m.status.name, (m.delivery_ms or 0) > 0)
        ('DELIVERED', True)
        """
        reason = self._drop_reason()
        if reason is not None:
            message.status = MessageStatus.FAILED
            self._log("WARNING", f"message {message.message_id} dropped ({reason})")
            return message
        message.sent_at = self._clock()
        self._deliver(message, self._latency_ms())
        return message

    def _drop_reason(self) -> Optional[str]:
        """Why the next packet is lost, or None when it should get through."""
        if not self.is_up:
            return "server down"
        if self._rng.random() < self.drop_rate:
            return "packet loss"
        return None

    def _deliver(self, message: Message, latency_ms: float) -> None:
        """Put the message in the receiver's inbox, or in their offline queue."""
        if message.receiver_id in self._inboxes:
            message.mark_delivered(message.sent_at + timedelta(milliseconds=latency_ms))
            self._inboxes[message.receiver_id].append(message)
            return
        message.status = MessageStatus.SENT
        self._offline.setdefault(message.receiver_id, deque()).append(message)

    def _latency_ms(self) -> float:
        """Draw one one-way delay from the configured normal distribution."""
        jitter = self.base_latency_ms * LATENCY_JITTER_RATIO
        return max(MIN_LATENCY_MS, self._rng.gauss(self.base_latency_ms, jitter))

    def fetch(self, user_id: int) -> list[Message]:
        """Drain and return a user's inbox.

        Parameters
            user_id -> int | connected user | 11
        Returns
            list[Message] -> oldest first; empty list if nothing waiting

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(seed=1)
        >>> _ = srv.connect(User(11, "hamza_s", "Hamza", UserRole.HEARING, "x"))
        >>> _ = srv.route(srv.create_message(1, 11, "hello"))
        >>> [m.content for m in srv.fetch(11)], srv.fetch(11)
        (['hello'], [])
        """
        inbox = self._inboxes.get(user_id)
        if not inbox:
            return []
        items = list(inbox)
        inbox.clear()
        return items

    def load_history(self, sessions_csv: Union[Path, str], messages_csv: Union[Path, str]) -> int:
        """Pre-load the synthetic chat history so ``history`` has something to show.

        Parameters
            sessions_csv -> Path|str | header: session_id,user_a_id,user_b_id,started_at,ended_at
            messages_csv -> Path|str | header: message_id,session_id,sender_id,receiver_id,...
        Returns
            int -> number of messages loaded, e.g. 337
        """
        by_id: dict[int, ChatSession] = {}
        with open(sessions_csv, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                ended = row["ended_at"]
                session = ChatSession(
                    int(row["session_id"]),
                    int(row["user_a_id"]),
                    int(row["user_b_id"]),
                    datetime.strptime(row["started_at"], DATETIME_FORMAT),
                    datetime.strptime(ended, DATETIME_FORMAT) if ended else None,
                )
                by_id[session.session_id] = session
        count = 0
        with open(messages_csv, newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                msg = Message.from_row(row)
                by_id[msg.session_id].messages.append(msg)
                count += 1
                self._next_message_id = max(self._next_message_id, msg.message_id + 1)
        for session in by_id.values():
            session.ended_at = None                    # re-open so users can continue chatting
            self._sessions[session.participants] = session
            self._next_session_id = max(self._next_session_id, session.session_id + 1)
        return count


class ChatClient:
    """One user's connection to the server, with retry / auto-reconnect (Risk 8).

    Parameter -> Datatype | Format | Example
        user        -> User                    | logged-in account             | User(...)
        server      -> ChatServer              | the (simulated) server        | ChatServer()
        max_retries -> int                     | attempts per connect/send >=1 | 3
        backoff_s   -> float                   | first wait; doubles on retry  | 0.25
        sleep       -> Callable[[float], None] | injectable for tests          | time.sleep
    """

    def __init__(self, user: User, server: ChatServer, max_retries: int = 3,
                 backoff_s: float = 0.25, sleep: Callable[[float], None] = time.sleep) -> None:
        self.user = user
        self.server = server
        self.max_retries = max_retries
        self.backoff_s = backoff_s
        self._sleep = sleep
        self.connected = False

    def connect(self) -> bool:
        """Connect, retrying with exponential back-off while the server is unreachable.

        Returns
            bool -> True once connected, False after max_retries failures

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(); srv.set_up(False)
        >>> u = User(1, "ayesha_k", "Ayesha", UserRole.DEAF, "x")
        >>> c = ChatClient(u, srv, sleep=lambda s: None)
        >>> c.connect()
        False
        >>> srv.set_up(True); c.connect()
        True
        """
        for attempt in range(self.max_retries):
            try:
                self.server.connect(self.user)
                self.connected = True
                return True
            except NetworkError:
                self._sleep(self.backoff_s * (2 ** attempt))
        self.connected = False
        return False

    def disconnect(self) -> None:
        """Close the connection.  Returns None."""
        self.server.disconnect(self.user.user_id)
        self.connected = False

    def open_session(self, peer: User) -> ChatSession:
        """Open (or resume) the chat with another user.

        Parameters
            peer -> User | the contact found by username | User(...)
        Returns
            ChatSession -> shared with the peer's client
        """
        return self.server.get_or_create_session(self.user.user_id, peer.user_id)

    def send_text(self, peer: User, text: str, source: MessageSource = MessageSource.TYPED,
                  confidence: Optional[float] = None) -> Message:
        """Send a text message; retries on packet loss.  Only text crosses the network.

        Parameters
            peer       -> User            | receiver                    | User(...)
            text       -> str             | 1-500 chars                 | "hello how are you"
            source     -> MessageSource   | SIGN if from DraftBuffer    | MessageSource.SIGN
            confidence -> Optional[float] | 0.0-1.0 average of draft    | 0.93
        Returns
            Message -> status DELIVERED / SENT / FAILED (after max_retries)
        Raises
            NetworkError -> not connected

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(seed=1)
        >>> a = User(1, "ayesha_k", "Ayesha", UserRole.DEAF, "x")
        >>> h = User(11, "hamza_s", "Hamza", UserRole.HEARING, "x")
        >>> ca, ch = ChatClient(a, srv), ChatClient(h, srv); _ = ca.connect(), ch.connect()
        >>> ca.send_text(h, "hello", MessageSource.SIGN, 0.93).status.name
        'DELIVERED'
        """
        if not self.connected:
            raise NetworkError("not connected to the server")
        msg = self.server.create_message(self.user.user_id, peer.user_id, text, source, confidence)
        for attempt in range(self.max_retries):
            self.server.route(msg)
            if msg.status is not MessageStatus.FAILED:
                break
            self._sleep(self.backoff_s * (2 ** attempt))
        return msg

    def receive(self) -> list[Message]:
        """Fetch waiting messages and mark them READ.

        Returns
            list[Message] -> oldest first, e.g. [Message(content='hello', status=READ, ...)]

        >>> from isharalink.accounts import UserRole
        >>> srv = ChatServer(seed=1)
        >>> a = User(1, "ayesha_k", "Ayesha", UserRole.DEAF, "x")
        >>> h = User(11, "hamza_s", "Hamza", UserRole.HEARING, "x")
        >>> ca, ch = ChatClient(a, srv), ChatClient(h, srv); _ = ca.connect(), ch.connect()
        >>> _ = ca.send_text(h, "hello")
        >>> [(m.content, m.status.name) for m in ch.receive()]
        [('hello', 'READ')]
        """
        messages = self.server.fetch(self.user.user_id) if self.connected else []
        for msg in messages:
            msg.mark_read()
        return messages
