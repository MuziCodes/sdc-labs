"""Text -> Sign pipeline (FR-04, FR-05, UR-05, Risk 3 & 10).

    typed English -> TextTokenizer -> SignTranslator --(SignDictionary look-up)--> PlaybackPlan
                                                                                      |
                                                              VideoPlayer (buffer queue) <-+
"""
from __future__ import annotations

import csv
import re
import sqlite3
import time
from collections import deque
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, Optional, Union

from .logging_utils import EventLogger


@dataclass
class SignEntry:  # pylint: disable=too-many-instance-attributes
    """One row of the sign video dictionary (a pre-recorded clip).

    Parameter -> Datatype | Format | Example
        entry_id          -> int   | 0 = let SQLite assign          | 12
        word              -> str   | lower-case gloss or phrase     | "thank you"
        category          -> str   | greetings/emergency/workplace/ | "greetings"
                                   | questions/pronouns/verbs/      |
                                   | responses/things/alphabet      |
        is_fingerspelling -> bool  | True for the 26 letter clips   | False
        video_file        -> str   | <category>/<word>.<ext>        | "videos/greetings/ty.mp4"
        video_format      -> str   | "mp4" or "webm"                | "mp4"
        duration_sec      -> float | clip length in seconds         | 2.4
        file_size_kb      -> int   | compressed size                | 812
        resolution        -> str   | WIDTHxHEIGHT (>= 720p, UR-05)  | "1280x720"
        fps               -> int   | frames per second              | 30
        source            -> str   | where the clip came from       | "PSL-Kaggle"
        added_on          -> str   | YYYY-MM-DD                     | "2026-10-14"
    """
    entry_id: int
    word: str
    category: str
    is_fingerspelling: bool
    video_file: str
    video_format: str
    duration_sec: float
    file_size_kb: int
    resolution: str = "1280x720"
    fps: int = 30
    source: str = "PSL-Kaggle"
    added_on: str = ""

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "SignEntry":
        """Build an entry from one ``sign_dictionary.csv`` row (all values are text).

        Parameters
            row -> dict[str, str] | keys = the field names above
        Returns
            SignEntry

        >>> e = SignEntry.from_row({"entry_id": "3", "word": "thank you", "category": "greetings",
        ...     "is_fingerspelling": "0", "video_file": "videos/greetings/thank_you.mp4",
        ...     "video_format": "mp4", "duration_sec": "2.4", "file_size_kb": "812",
        ...     "resolution": "1280x720", "fps": "30", "source": "PSL-Kaggle",
        ...     "added_on": "2026-10-14"})
        >>> (e.word, e.is_fingerspelling, e.duration_sec)
        ('thank you', False, 2.4)
        """
        return cls(
            int(row["entry_id"]),
            row["word"],
            row["category"],
            row["is_fingerspelling"] == "1",
            row["video_file"],
            row["video_format"],
            float(row["duration_sec"]),
            int(row["file_size_kb"]),
            row.get("resolution", "1280x720"),
            int(row.get("fps", 30)),
            row.get("source", ""),
            row.get("added_on", ""),
        )

    def exists_on_disk(self, video_root: Union[Path, str]) -> bool:
        """Is the clip file really there?  (The lab dataset ships metadata only.)

        Parameters
            video_root -> Path|str | folder that contains ``videos/`` | "data"
        Returns
            bool

        >>> entry = SignEntry(1, "hello", "greetings", False, "videos/hello.mp4", "mp4", 1.0, 100)
        >>> entry.exists_on_disk("/nonexistent")
        False
        """
        return (Path(video_root) / self.video_file).is_file()


class SignDictionary:
    """SQLite-backed keyword index of the clip library (FR-04, architecture: SQLite).

    Parameter -> Datatype | Format | Example
        db_path -> Path|str | SQLite file, or ":memory:" | "data/isharalink.db"
    """
    SCHEMA = """
        CREATE TABLE IF NOT EXISTS sign_entries (
            entry_id INTEGER PRIMARY KEY, word TEXT NOT NULL UNIQUE, category TEXT NOT NULL,
            is_fingerspelling INTEGER NOT NULL DEFAULT 0, video_file TEXT NOT NULL,
            video_format TEXT NOT NULL, duration_sec REAL NOT NULL, file_size_kb INTEGER NOT NULL,
            resolution TEXT, fps INTEGER, source TEXT, added_on TEXT);
        CREATE INDEX IF NOT EXISTS idx_sign_category ON sign_entries(category);
    """

    def __init__(self, db_path: Union[Path, str] = ":memory:") -> None:
        self.db_path = str(db_path)
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(self.SCHEMA)

    @staticmethod
    def _to_entry(row: sqlite3.Row) -> SignEntry:
        return SignEntry(
            row["entry_id"],
            row["word"],
            row["category"],
            bool(row["is_fingerspelling"]),
            row["video_file"],
            row["video_format"],
            row["duration_sec"],
            row["file_size_kb"],
            row["resolution"] or "",
            row["fps"] or 30,
            row["source"] or "",
            row["added_on"] or "",
        )

    def build_from_csv(self, csv_path: Union[Path, str]) -> int:
        """(Re)load the table from ``sign_dictionary.csv`` - how the dictionary is updated
        without touching application code (Maintenance & Support).

        Parameters
            csv_path -> Path|str | header = SignEntry field names | "data/sign_dictionary.csv"
        Returns
            int -> rows inserted/updated, e.g. 114
        """
        with open(csv_path, newline="", encoding="utf-8") as fh:
            entries = [SignEntry.from_row(r) for r in csv.DictReader(fh)]
        rows = [
            (
                e.entry_id, e.word, e.category, int(e.is_fingerspelling), e.video_file,
                e.video_format, e.duration_sec, e.file_size_kb, e.resolution,
                e.fps, e.source, e.added_on,
            )
            for e in entries
        ]
        self._conn.executemany(
            "INSERT OR REPLACE INTO sign_entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            rows,
        )
        self._conn.commit()
        return len(entries)

    def add_entry(self, entry: SignEntry) -> int:
        """Insert one new clip.

        Parameters
            entry -> SignEntry | word must be new; entry_id 0 = auto | SignEntry(0, "hello", ...)
        Returns
            int -> the entry_id used, e.g. 1
        Raises
            ValueError -> the word already exists

        >>> d = SignDictionary()
        >>> clip = SignEntry(0, "hello", "greetings", False, "videos/hello.mp4", "mp4", 1.8, 640)
        >>> d.add_entry(clip)
        1
        >>> d.add_entry(clip)
        Traceback (most recent call last):
        ...
        ValueError: 'hello' is already in the dictionary
        """
        try:
            cur = self._conn.execute(
                "INSERT INTO sign_entries VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (entry.entry_id or None, entry.word, entry.category, int(entry.is_fingerspelling),
                 entry.video_file, entry.video_format, entry.duration_sec, entry.file_size_kb,
                 entry.resolution, entry.fps, entry.source, entry.added_on))
        except sqlite3.IntegrityError:
            raise ValueError(f"'{entry.word}' is already in the dictionary") from None
        self._conn.commit()
        if cur.lastrowid is None:
            raise RuntimeError("SQLite did not return a lastrowid after INSERT")
        return int(cur.lastrowid)

    def lookup(self, word: str) -> Optional[SignEntry]:
        """Exact keyword match.

        Parameters
            word -> str | any case; surrounding spaces ignored | "Thank You"
        Returns
            Optional[SignEntry] -> the clip record, or None if there is no sign

        >>> d = demo_dictionary(); d.lookup("  Thank You ").video_file
        'videos/greetings/thank_you.mp4'
        >>> d.lookup("netflix") is None
        True
        """
        row = self._conn.execute("SELECT * FROM sign_entries WHERE word = ?",
                                 (word.strip().lower(),)).fetchone()
        return self._to_entry(row) if row else None

    def has(self, word: str) -> bool:
        """Parameters: word -> str | "help".  Returns bool -> True if a clip exists."""
        return self.lookup(word) is not None

    def search(self, prefix: str, limit: int = 10) -> list[SignEntry]:
        """Dictionary browsing for the CLI ``dict`` command.

        Parameters
            prefix -> str | starts-with text, case-insensitive | "he"
            limit  -> int | max rows | 5
        Returns
            list[SignEntry] -> alphabetical, e.g. [SignEntry(word='hello'), SignEntry(word='help')]

        >>> [e.word for e in demo_dictionary().search("he")]
        ['hello', 'help']
        """
        pattern = prefix.strip().lower().replace("%", "").replace("_", "") + "%"
        rows = self._conn.execute(
            "SELECT * FROM sign_entries WHERE word LIKE ? ORDER BY word LIMIT ?",
            (pattern, limit),
        ).fetchall()
        return [self._to_entry(r) for r in rows]

    def phrases(self) -> set[str]:
        """All multi-word entries - the tokenizer needs them to match 'thank you' as one sign.

        Returns
            set[str] -> e.g. {'thank you', 'good morning', 'how are you'}

        >>> demo_dictionary().phrases()
        {'thank you'}
        """
        rows = self._conn.execute("SELECT word FROM sign_entries WHERE word LIKE '% %'").fetchall()
        return {r["word"] for r in rows}

    def categories(self) -> dict[str, int]:
        """Returns dict[str, int] -> clips per category, e.g. {'alphabet': 26, ...}."""
        rows = self._conn.execute(
            "SELECT category, COUNT(*) AS n FROM sign_entries "
            "GROUP BY category ORDER BY category"
        ).fetchall()
        return {r["category"]: r["n"] for r in rows}

    def count(self) -> int:
        """Returns int -> total number of clips (0 for an empty dictionary)."""
        return int(self._conn.execute("SELECT COUNT(*) FROM sign_entries").fetchone()[0])

    def close(self) -> None:
        """Close the database connection.  Returns None."""
        self._conn.close()


def demo_dictionary() -> SignDictionary:
    """Tiny in-memory dictionary used by the examples and unit tests.

    Returns
        SignDictionary -> words: hello, help, name, thank you, what, your, + letters a-z
    """
    dictionary = SignDictionary()
    rows = [("hello", "greetings"), ("help", "emergency"), ("name", "things"),
            ("thank you", "greetings"), ("what", "questions"), ("your", "pronouns")]
    for idx, (word, cat) in enumerate(rows, start=1):
        clip_path = f"videos/{cat}/{word.replace(' ', '_')}.mp4"
        dictionary.add_entry(SignEntry(idx, word, cat, False, clip_path, "mp4", 1.8, 640))
    for idx, ch in enumerate("abcdefghijklmnopqrstuvwxyz", start=100):
        clip_path = f"videos/alphabet/{ch}.mp4"
        dictionary.add_entry(SignEntry(idx, ch, "alphabet", True, clip_path, "mp4", 0.9, 280))
    return dictionary


class TextTokenizer:
    """Turns an English sentence into dictionary keywords (FR-04).
    Steps: lower-case -> split words -> match multi-word phrases (longest first) ->
    apply aliases (i -> me) -> drop filler words that sign language does not use.

    Parameter -> Datatype | Format | Example
        phrases   -> Iterable[str]      | multi-word dictionary entries | {"thank you"}
        aliases   -> Optional[dict]     | word -> dictionary word       | {"thanks": "thank you"}
        stopwords -> Optional[set[str]] | words to drop                 | {"the", "is"}
    """
    DEFAULT_STOPWORDS = frozenset({
        "a", "an", "the", "is", "are", "am", "was", "were", "be", "been", "to", "of",
        "at", "in", "on", "for", "and", "will", "would", "do", "does", "did", "can",
        "could", "shall", "it", "this", "that", "so", "let's", "it's", "there",
    })
    DEFAULT_ALIASES = {
        "i": "me", "i'm": "me", "i'll": "me", "i've": "me", "what's": "what",
        "who's": "who", "where's": "where", "how's": "how", "you're": "you",
        "we're": "we", "yours": "your", "thanks": "thank you", "hi": "hello",
        "bye": "goodbye", "okay": "ok", "mom": "mother", "dad": "father",
        "doc": "doctor", "don't": "no", "salaam": "salam",
    }
    _WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")

    def __init__(self, phrases: Iterable[str] = (), aliases: Optional[dict[str, str]] = None,
                 stopwords: Optional[set[str]] = None) -> None:
        self.phrases = {p.lower() for p in phrases}
        self.aliases = dict(self.DEFAULT_ALIASES if aliases is None else aliases)
        self.stopwords = set(self.DEFAULT_STOPWORDS if stopwords is None else stopwords)
        self._max_phrase = max((len(p.split()) for p in self.phrases), default=1)

    def normalize_word(self, word: str) -> Optional[str]:
        """Drop stopwords and map aliases for a single lower-case word."""
        if word in self.stopwords:
            return None
        return self.aliases.get(word, word)

    def tokenize(self, text: str) -> list[str]:
        """Sentence -> ordered keyword list.

        Parameters
            text -> str | any typed English, punctuation allowed | "Thanks, Ali! What's your name?"
        Returns
            list[str] -> lower-case keywords, e.g. ['thank you', 'ali', 'what', 'your', 'name']

        >>> tk = TextTokenizer(phrases={"thank you", "how are you"})
        >>> tk.tokenize("Thanks, Ali! What's your name?")
        ['thank you', 'ali', 'what', 'your', 'name']
        >>> tk.tokenize("Hello, how are you?")
        ['hello', 'how are you']
        >>> tk.tokenize("I need help.")
        ['me', 'need', 'help']
        """
        words = self._WORD.findall(text.lower())
        tokens: list[str] = []
        i = 0
        while i < len(words):
            for n in range(min(self._max_phrase, len(words) - i), 1, -1):  # longest phrase first
                candidate = " ".join(words[i:i + n])
                if candidate in self.phrases:
                    tokens.append(candidate)
                    i += n
                    break
            else:
                normalized = self.normalize_word(words[i])
                i += 1
                if normalized is not None:
                    tokens.append(normalized)
        return tokens


@dataclass
class PlaybackPlan:
    """The ordered list of clips for one sentence (output of SignTranslator).

    Parameter -> Datatype | Format | Example
        text          -> str              | the original sentence                | "Thanks Ali"
        clips         -> list[SignEntry]  | play order                           | [SignEntry(...)]
        matched       -> list[str]        | tokens that had a real sign          | ["thank you"]
        fingerspelled -> list[str]        | tokens spelled letter by letter      | ["ali"]
        skipped       -> list[str]        | tokens with nothing to show (digits) | ["3"]
    """
    text: str
    clips: list[SignEntry] = field(default_factory=list)
    matched: list[str] = field(default_factory=list)
    fingerspelled: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)

    @property
    def words(self) -> list[str]:
        """Returns list[str] -> clip words in play order, e.g. ['thank you', 'a', 'l', 'i']."""
        return [c.word for c in self.clips]

    @property
    def total_duration_sec(self) -> float:
        """Returns float -> summed clip length in seconds, e.g. 4.5."""
        return round(sum(c.duration_sec for c in self.clips), 2)


class SignTranslator:
    """English text -> PlaybackPlan, with fingerspelling fallback (FR-04, FR-05).

    Parameter -> Datatype | Format | Example
        dictionary -> SignDictionary         | clip index                 | SignDictionary(...)
        tokenizer  -> TextTokenizer          | sentence splitter          | TextTokenizer(phrases)
        logger     -> Optional[EventLogger]  | receives unknown tokens    | EventLogger()
    """

    def __init__(self, dictionary: SignDictionary, tokenizer: TextTokenizer,
                 logger: Optional[EventLogger] = None) -> None:
        self.dictionary = dictionary
        self.tokenizer = tokenizer
        self.logger = logger

    def spell(self, word: str) -> list[SignEntry]:
        """Fingerspelling fallback: one letter clip per character (FR-05).

        Parameters
            word -> str | letters a-z; other characters are ignored | "ali"
        Returns
            list[SignEntry] -> e.g. [SignEntry(word='a'), SignEntry(word='l'), SignEntry(word='i')]

        >>> tr = SignTranslator(demo_dictionary(), TextTokenizer())
        >>> [c.word for c in tr.spell("Ali")]
        ['a', 'l', 'i']
        """
        clips = (self.dictionary.lookup(ch) for ch in word.lower() if ch.isalpha())
        return [c for c in clips if c is not None and c.is_fingerspelling]

    def translate(self, text: str) -> PlaybackPlan:
        """Sentence -> clips: keyword match first, spelling for unknown words.

        Parameters
            text -> str | typed English | "Thanks Ali, what's your name?"
        Returns
            PlaybackPlan -> e.g. words == ['thank you', 'a', 'l', 'i', 'what', 'your', 'name']

        >>> tr = SignTranslator(demo_dictionary(), TextTokenizer(phrases={"thank you"}))
        >>> plan = tr.translate("Thanks Ali, what's your name?")
        >>> plan.words
        ['thank you', 'a', 'l', 'i', 'what', 'your', 'name']
        >>> plan.matched, plan.fingerspelled
        (['thank you', 'what', 'your', 'name'], ['ali'])
        >>> tr.translate("meet at 3").skipped
        ['3']
        """
        plan = PlaybackPlan(text)
        for token in self.tokenizer.tokenize(text):
            entry = self.dictionary.lookup(token)
            if entry is not None:
                plan.clips.append(entry)
                plan.matched.append(token)
                continue
            if self.logger:
                self.logger.unknown_token(token)
            spelled = self.spell(token)
            if spelled:
                plan.clips.extend(spelled)
                plan.fingerspelled.append(token)
            else:
                plan.skipped.append(token)
        return plan


class VideoPlayer:  # pylint: disable=too-many-instance-attributes
    """Plays clips back-to-back from a pre-loaded buffer queue so cuts never stutter
    (UR-05, Risk 3).  CLI edition: 'playing' prints a line (and can wait the clip length).

    Parameter -> Datatype | Format | Example
        buffer_size -> int                     | clips pre-loaded ahead, >= 1 | 3
        realtime    -> bool                    | True = wait the clip length  | False
        output      -> Callable[[str], None]   | where the 'video' lines go   | print
        sleep       -> Callable[[float], None] | injectable for tests         | time.sleep
    """

    def __init__(
        self,
        buffer_size: int = 3,
        realtime: bool = False,
        output: Callable[[str], None] = print,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if buffer_size < 1:
            raise ValueError("buffer_size must be at least 1")
        self.buffer_size = buffer_size
        self.realtime = realtime
        self.output = output
        self._sleep = sleep
        self._pending: deque[SignEntry] = deque()
        self._buffer: deque[SignEntry] = deque()
        self._batch_total = 0
        self._batch_done = 0
        self.played: list[SignEntry] = []
        self.underruns = 0

    @property
    def remaining(self) -> int:
        """Returns int -> clips still waiting (buffered + pending)."""
        return len(self._buffer) + len(self._pending)

    def enqueue(self, plan: PlaybackPlan) -> int:
        """Queue a plan's clips and pre-load the first few.

        Parameters
            plan -> PlaybackPlan | output of SignTranslator.translate | PlaybackPlan(...)
        Returns
            int -> number of clips queued, e.g. 3
        """
        self._pending.extend(plan.clips)
        self._batch_total += len(plan.clips)
        self.preload()
        return len(plan.clips)

    def preload(self) -> int:
        """Move clips from the pending queue into the ready buffer (up to buffer_size).

        Returns
            int -> clips moved, e.g. 3
        """
        moved = 0
        while self._pending and len(self._buffer) < self.buffer_size:
            self._buffer.append(self._pending.popleft())
            moved += 1
        return moved

    def play_next(self) -> Optional[SignEntry]:
        """Play the next buffered clip and refill the buffer behind it.

        Returns
            Optional[SignEntry] -> the clip played, or None when nothing is left

        >>> p = VideoPlayer(output=print)
        >>> plan = SignTranslator(demo_dictionary(), TextTokenizer()).translate("what name")
        >>> _ = p.enqueue(plan); _ = p.play_next()
          >> [1/2] what           (1.8 s, mp4)
        """
        if not self._buffer:
            if not self._pending:
                return None
            self.underruns += 1                     # buffer starved: had to load synchronously
            self.preload()
        clip = self._buffer.popleft()
        self._batch_done += 1
        self.output(f"  >> [{self._batch_done}/{self._batch_total}] {clip.word:<14} "
                    f"({clip.duration_sec:.1f} s, {clip.video_format})")
        if self.realtime:
            self._sleep(clip.duration_sec)
        self.played.append(clip)
        self.preload()
        if self.remaining == 0:
            self._batch_total = self._batch_done = 0
        return clip

    def play_all(self) -> list[str]:
        """Play every queued clip in order.

        Returns
            list[str] -> words played in this call, e.g. ['what', 'your', 'name']

        >>> p = VideoPlayer(output=lambda s: None)
        >>> plan = SignTranslator(demo_dictionary(), TextTokenizer()).translate("what your name")
        >>> _ = p.enqueue(plan)
        >>> p.play_all(), p.underruns
        (['what', 'your', 'name'], 0)
        """
        words = []
        while (clip := self.play_next()) is not None:
            words.append(clip.word)
        return words

    def clear(self) -> None:
        """Stop and empty all queues (history in ``played`` is kept).  Returns None."""
        self._pending.clear()
        self._buffer.clear()
        self._batch_total = self._batch_done = 0
