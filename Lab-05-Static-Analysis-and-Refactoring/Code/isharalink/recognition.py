"""Sign -> Text pipeline (FR-01, FR-02, UR-03, Risk 7).

    CameraFeed -> LandmarkExtractor -> SignClassifier -> DraftBuffer
                     (SignRecognitionEngine wires them together)

In the CLI edition there is no physical webcam: ``CameraFeed`` *replays* recorded
MediaPipe-style hand landmarks (21 points x 3 coords = 63 numbers per frame) from
``data/landmark_samples.csv``.  Everything after the camera behaves like the real thing.
"""
from __future__ import annotations

import csv
import json
import math
import random
import time
from collections import deque
from dataclasses import dataclass, replace
from itertools import groupby
from pathlib import Path
from typing import Iterator, Optional, Union

from .config import (
    CONFIDENCE_THRESHOLD,
    FEATURES_PER_FRAME,
    LATENCY_TARGET_MS,
    MIN_BRIGHTNESS,
    TARGET_CAMERA_FPS,
)
from .errors import CameraError
from .logging_utils import EventLogger

MIN_HAND_SCALE = 1e-6


def iter_landmark_samples(
    csv_path: Union[Path, str],
) -> Iterator[tuple[str, str, str, list[tuple[float, list[float]]]]]:
    """Stream ``landmark_samples.csv`` one recorded sign at a time.

    Parameters
        csv_path -> Path|str | header: sample_id,label,signer_id,split,frame_idx,brightness,x0..z20
    Yields
        tuple[str, str, str, list[tuple[float, list[float]]]]
        -> (sample_id, label, split, [(brightness, 63 floats), ...])
        e.g. ('S0001', 'hello', 'train', [(142.0, [0.51, 0.72, 0.0, ...]), ...])
    """
    with open(csv_path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        header = next(reader, None)
        if header is None:
            return
        first = header.index("x0")
        for sample_id, grouped in groupby(reader, key=lambda r: r[0]):
            rows = list(grouped)
            frames = [(float(r[5]), [float(v) for v in r[first:]]) for r in rows]
            yield sample_id, rows[0][1], rows[0][3], frames


@dataclass
class LandmarkFrame:
    """One camera frame after MediaPipe: 21 hand landmarks flattened to 63 numbers.

    Parameter -> Datatype | Format | Example
        frame_id     -> int           | increasing counter                     | 1204
        timestamp_ms -> float         | ms since the stream started            | 40.0
        landmarks    -> list[float]   | [x0,y0,z0 ... x20,y20,z20]             | [0.51, 0.72, ...]
        brightness   -> float         | mean pixel value 0-255                 | 142.0
        label_hint   -> Optional[str] | ground-truth sign when replaying data  | "hello"
    """
    frame_id: int
    timestamp_ms: float
    landmarks: list[float]
    brightness: float
    label_hint: Optional[str] = None

    def points(self) -> list[tuple[float, float, float]]:
        """Regroup the flat list into 21 (x, y, z) tuples.

        Returns
            list[tuple[float, float, float]] -> e.g. [(0.51, 0.72, 0.0), ...]

        >>> f = LandmarkFrame(1, 0.0, [0.1, 0.2, 0.3] * 21, 120.0)
        >>> len(f.points()), f.points()[0]
        (21, (0.1, 0.2, 0.3))
        """
        values = self.landmarks
        return [(values[i], values[i + 1], values[i + 2]) for i in range(0, len(values), 3)]


class CameraFeed:  # pylint: disable=too-many-instance-attributes
    """Simulated webcam that replays recorded signs (FR-01).

    Parameter -> Datatype | Format | Example
        landmarks_csv -> Optional[Path|str] | landmark_samples.csv              | "data/lm.csv"
        device_index  -> int                | camera number, 0 = default        | 0
        fps           -> int                | >= 15 (FR-01), optimal 30         | 30
        gap_frames    -> int                | 'hand lowered' frames between     | 3
        seed          -> Optional[int]      | RNG seed for repeatable runs      | 7
    """

    def __init__(
        self,
        landmarks_csv: Optional[Union[Path, str]] = None,
        device_index: int = 0,
        fps: int = TARGET_CAMERA_FPS,
        gap_frames: int = 3,
        seed: Optional[int] = None,
    ) -> None:
        self.landmarks_csv = Path(landmarks_csv) if landmarks_csv else None
        self.device_index = device_index
        self.fps = fps
        self.gap_frames = gap_frames
        self._rng = random.Random(seed)  # nosec B311
        self._library: dict[str, list[tuple[str, list[tuple[float, list[float]]]]]] = {}
        self._queue: deque[Optional[LandmarkFrame]] = deque()
        self._opened = False
        self._lighting: Optional[float] = None
        self._frame_counter = 0

    @property
    def is_opened(self) -> bool:
        """Returns bool -> True between open() and close()."""
        return self._opened

    def open(self) -> bool:
        """Switch the camera on (loads the replay library on first use).

        Returns
            bool -> True when ready
        Raises
            CameraError -> no landmark file configured / found

        >>> CameraFeed().open()
        Traceback (most recent call last):
        ...
        isharalink.errors.CameraError: camera device 0 not found
        """
        if not self._library:
            if self.landmarks_csv is None or not self.landmarks_csv.exists():
                raise CameraError(f"camera device {self.device_index} not found")
            for _sid, label, split, frames in iter_landmark_samples(self.landmarks_csv):
                self._library.setdefault(label, []).append((split, frames))
        self._opened = True
        return True

    def close(self) -> None:
        """Switch the camera off and drop pending frames.  Returns None."""
        self._opened = False
        self._queue.clear()

    def available_labels(self) -> list[str]:
        """Signs the replay library can perform.

        Returns
            list[str] -> sorted, e.g. ['a', 'b', ..., 'hello', 'help', ...]
        """
        return sorted(self._library)

    def set_lighting(self, brightness: Optional[float]) -> None:
        """Simulate a dim room (Risk 7).  Frames queued afterwards get this brightness
        and, below MIN_BRIGHTNESS, extra landmark jitter like a real noisy webcam.

        Parameters
            brightness -> Optional[float] | 0-255, None = use recorded value | 40.0
        Returns
            None
        """
        self._lighting = brightness

    def queue_sign(self, label: str, split: Optional[str] = None) -> int:
        """Make the 'signer' perform one sign: append its frames, then a few empty frames.

        Parameters
            label -> str           | a value from available_labels()         | "hello"
            split -> Optional[str] | restrict to "train" / "test" recordings | "test"
        Returns
            int -> number of hand frames queued, e.g. 8
        Raises
            CameraError -> camera closed;  ValueError -> unknown label

        >>> from isharalink.config import LANDMARKS_CSV
        >>> cam = CameraFeed(LANDMARKS_CSV, seed=1); _ = cam.open()
        >>> cam.queue_sign("hello", split="test")
        8
        >>> cam.queue_sign("zzz")
        Traceback (most recent call last):
        ...
        ValueError: unknown sign label 'zzz'
        """
        if not self._opened:
            raise CameraError("camera is closed")
        if label not in self._library:
            raise ValueError(f"unknown sign label '{label}'")
        options = [f for s, f in self._library[label] if split is None or s == split] or [
            f for _s, f in self._library[label]
        ]
        frames = self._rng.choice(options)
        for brightness, values in frames:
            if self._lighting is not None:
                brightness = self._lighting + self._rng.gauss(0, 2)
                if self._lighting < MIN_BRIGHTNESS:
                    values = [v + self._rng.gauss(0, 0.012) for v in values]
            self._frame_counter += 1
            timestamp = self._frame_counter * 1000.0 / self.fps
            self._queue.append(
                LandmarkFrame(self._frame_counter, timestamp, list(values), brightness, label)
            )
        self._queue.extend([None] * self.gap_frames)
        return len(frames)

    def has_pending(self) -> bool:
        """Returns bool -> True while queued frames (or gaps) remain."""
        return bool(self._queue)

    def read(self) -> Optional[LandmarkFrame]:
        """Grab the next frame, like ``cv2.VideoCapture.read``.

        Returns
            Optional[LandmarkFrame] -> a frame, or None when no hand is visible
        Raises
            CameraError -> camera is closed (disconnect)
        """
        if not self._opened:
            raise CameraError("camera is closed")
        return self._queue.popleft() if self._queue else None


class LandmarkExtractor:
    """Normalises landmarks and checks lighting (FR-02, Risk 7).

    Parameter -> Datatype | Format | Example
        min_brightness -> float | 0-255 mean pixel value; below = "Poor Lighting Detected" | 60.0
    """
    WRIST = 0
    MIDDLE_MCP = 9          # base knuckle of the middle finger: used as the palm-size ruler

    def __init__(self, min_brightness: float = MIN_BRIGHTNESS) -> None:
        self.min_brightness = min_brightness

    def is_poor_lighting(self, brightness: float) -> bool:
        """Parameters: brightness -> float | 0-255 | 41.0.   Returns bool -> True if too dark.

        >>> LandmarkExtractor().is_poor_lighting(41.0), LandmarkExtractor().is_poor_lighting(140.0)
        (True, False)
        """
        return brightness < self.min_brightness

    def normalize(self, landmarks: list[float]) -> list[float]:
        """Make features independent of where the hand is and how big it appears:
        subtract the wrist, divide by the wrist-to-middle-knuckle distance.

        Parameters
            landmarks -> list[float] | 63 raw values [x0,y0,z0 ...] | [0.5, 0.7, 0.0, ...]
        Returns
            list[float] -> 63 normalised values; the wrist becomes (0, 0, 0)
        Raises
            ValueError -> wrong length or zero-size hand

        >>> raw = [0.0] * 63
        >>> raw[0:3] = [0.5, 0.7, 0.0]          # wrist
        >>> raw[27:30] = [0.5, 0.5, 0.0]        # middle knuckle, 0.2 above the wrist
        >>> out = LandmarkExtractor().normalize(raw)
        >>> [round(v, 3) for v in out[0:3]], [round(v, 3) for v in out[27:30]]
        ([0.0, 0.0, 0.0], [0.0, -1.0, 0.0])
        """
        if len(landmarks) != FEATURES_PER_FRAME:
            raise ValueError(f"expected {FEATURES_PER_FRAME} values, got {len(landmarks)}")
        wrist = landmarks[0:3]
        mcp_offset = self.MIDDLE_MCP * 3
        scale = math.dist(wrist, landmarks[mcp_offset:mcp_offset + 3])
        if scale < MIN_HAND_SCALE:
            raise ValueError("hand has zero size")
        return [(landmarks[i] - wrist[i % 3]) / scale
                for i in range(FEATURES_PER_FRAME)]

    def extract(self, frame: LandmarkFrame) -> Optional[list[float]]:
        """Frame -> feature vector, or None if MediaPipe saw no usable hand.

        Parameters
            frame -> LandmarkFrame | one camera frame | LandmarkFrame(...)
        Returns
            Optional[list[float]] -> 63 normalised floats, or None

        >>> LandmarkExtractor().extract(LandmarkFrame(1, 0.0, [0.0] * 63, 120.0)) is None
        True
        """
        if len(frame.landmarks) != FEATURES_PER_FRAME or not any(frame.landmarks):
            return None
        try:
            return self.normalize(frame.landmarks)
        except ValueError:
            return None


@dataclass
class Prediction:
    """Result of classifying one sign.

    Parameter -> Datatype | Format | Example
        label      -> str   | dictionary word, lower-case | "hello"
        confidence -> float | 0.0-1.0                     | 0.934
        latency_ms -> float | milliseconds, target < 200  | 38.2
    """
    label: str
    confidence: float
    latency_ms: float

    def is_confident(self, threshold: float = CONFIDENCE_THRESHOLD) -> bool:
        """Parameters: threshold -> float | 0.0-1.0 | 0.6.   Returns bool.

        >>> p1, p2 = Prediction("hello", 0.93, 12.0), Prediction("help", 0.41, 12.0)
        >>> p1.is_confident(), p2.is_confident()
        (True, False)
        """
        return self.confidence >= threshold

    def meets_latency_target(self, limit_ms: float = LATENCY_TARGET_MS) -> bool:
        """Parameters: limit_ms -> float | milliseconds | 200.0.   Returns bool -> FR-02 check.

        >>> p1, p2 = Prediction("hello", 0.93, 12.0), Prediction("hello", 0.93, 250.0)
        >>> p1.meets_latency_target(), p2.meets_latency_target()
        (True, False)
        """
        return self.latency_ms < limit_ms

    def __str__(self) -> str:
        """Returns str, e.g. ``'hello (93.4%, 12.0 ms)'``."""
        return f"{self.label} ({self.confidence * 100:.1f}%, {self.latency_ms:.1f} ms)"


class SignClassifier:
    """Nearest-centroid sign classifier - a lightweight stand-in for the TFLite/ONNX LSTM.
    Same interface (features in -> label + confidence out), runs on any CPU in pure Python.

    Parameter -> Datatype | Format | Example
        temperature -> float | softmax sharpness, > 0; smaller = more confident | 0.12
    """

    def __init__(self, temperature: float = 0.12) -> None:
        self.temperature = temperature
        self._centroids: dict[str, list[float]] = {}

    @property
    def labels(self) -> list[str]:
        """Returns list[str] -> sorted labels the model knows, e.g. ['a', 'b', ..., 'water']."""
        return sorted(self._centroids)

    def fit(self, samples: dict[str, list[list[float]]]) -> int:
        """Learn one centroid per label.

        Parameters
            samples -> dict[str, list[list[float]]] | label -> list of 63-float vectors
        Returns
            int -> number of classes learned

        >>> clf = SignClassifier()
        >>> clf.fit({"yes": [[0.0] * 63, [0.2] * 63], "no": [[1.0] * 63]})
        2
        >>> clf.predict([0.0] * 63).label
        'yes'
        """
        self._centroids = {
            lab: [sum(col) / len(col) for col in zip(*vecs)]
            for lab, vecs in samples.items()
            if vecs
        }
        return len(self._centroids)

    def train_from_csv(self, csv_path: Union[Path, str], extractor: LandmarkExtractor,
                       split: str = "train") -> int:
        """Train from the recorded landmark file (one averaged vector per recorded sign).

        Parameters
            csv_path  -> Path|str          | landmark_samples.csv      | "data/landmarks.csv"
            extractor -> LandmarkExtractor | provides normalize()      | LandmarkExtractor()
            split     -> str               | "train" keeps hold-out    | "train"
        Returns
            int -> number of classes learned, e.g. 114
        """
        bucket: dict[str, list[list[float]]] = {}
        for _sid, label, row_split, frames in iter_landmark_samples(csv_path):
            if row_split != split:
                continue
            feats = [extractor.normalize(v) for _b, v in frames]
            bucket.setdefault(label, []).append([sum(c) / len(c) for c in zip(*feats)])
        return self.fit(bucket)

    def save(self, path: Union[Path, str]) -> None:
        """Write the model as JSON.

        Parameters
            path -> Path|str | *.json | "data/sign_model.json"
        Returns
            None
        """
        payload = {
            "temperature": self.temperature,
            "centroids": {k: [round(x, 5) for x in v] for k, v in self._centroids.items()},
        }
        Path(path).write_text(json.dumps(payload), encoding="utf-8")

    def load(self, path: Union[Path, str]) -> int:
        """Read a model written by :meth:`save`.

        Parameters
            path -> Path|str | existing *.json | "data/sign_model.json"
        Returns
            int -> number of classes loaded
        """
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        self.temperature = payload["temperature"]
        self._centroids = payload["centroids"]
        return len(self._centroids)

    def predict(self, features: list[float]) -> Prediction:
        """Classify one 63-float feature vector.

        Parameters
            features -> list[float] | normalised landmarks from LandmarkExtractor
        Returns
            Prediction -> label, softmax confidence (0-1) and inference time in ms
        Raises
            RuntimeError -> no model;  ValueError -> wrong vector length

        >>> clf = SignClassifier(); _ = clf.fit({"yes": [[0.0] * 63], "no": [[1.0] * 63]})
        >>> p = clf.predict([0.05] * 63); (p.label, p.confidence > 0.9)
        ('yes', True)
        """
        if not self._centroids:
            raise RuntimeError("classifier has no model: call fit(), train_from_csv() or load()")
        if len(features) != FEATURES_PER_FRAME:
            raise ValueError(f"expected {FEATURES_PER_FRAME} features, got {len(features)}")
        t0 = time.perf_counter()
        dist = {lab: math.dist(features, c) for lab, c in self._centroids.items()}
        best = min(dist, key=dist.__getitem__)
        denom = sum(math.exp(-(d - dist[best]) / self.temperature) for d in dist.values())
        return Prediction(best, 1.0 / denom, (time.perf_counter() - t0) * 1000.0)


class DraftBuffer:
    """Holds recognised signs until the signer confirms or clears them (UR-03).

    Parameter -> Datatype | Format | Example
        min_confidence -> float | 0.0-1.0; weaker predictions are rejected | 0.6
        max_tokens     -> int   | safety cap on one draft                  | 30
    """

    def __init__(self, min_confidence: float = CONFIDENCE_THRESHOLD, max_tokens: int = 30) -> None:
        self.min_confidence = min_confidence
        self.max_tokens = max_tokens
        self.tokens: list[str] = []
        self.confidences: list[float] = []

    @staticmethod
    def _is_letter(token: str) -> bool:
        return len(token) == 1 and token.isalpha()

    @property
    def text(self) -> str:
        """Current draft as readable text: consecutive single letters are joined into a word
        (fingerspelling), everything else is space-separated.

        Returns
            str -> e.g. 'hello ali thank you'

        >>> d = DraftBuffer()
        >>> for lab in ["hello", "a", "l", "i", "thank you"]: _ = d.add(Prediction(lab, 0.9, 5.0))
        >>> d.text
        'hello ali thank you'
        """
        words: list[str] = []
        prev_letter = False
        for tok in self.tokens:
            letter = self._is_letter(tok)
            if letter and prev_letter:
                words[-1] += tok
            else:
                words.append(tok)
            prev_letter = letter
        return " ".join(words)

    @property
    def is_empty(self) -> bool:
        """Returns bool -> True when nothing is drafted."""
        return not self.tokens

    def add(self, prediction: Prediction) -> bool:
        """Add a recognised sign if it is confident enough.

        Parameters
            prediction -> Prediction | output of SignClassifier.predict
        Returns
            bool -> True if added; False if rejected (low confidence or draft full)

        >>> d = DraftBuffer()
        >>> d.add(Prediction("hello", 0.93, 5.0)), d.add(Prediction("help", 0.41, 5.0)), d.text
        (True, False, 'hello')
        """
        if not prediction.is_confident(self.min_confidence) or len(self.tokens) >= self.max_tokens:
            return False
        self.tokens.append(prediction.label)
        self.confidences.append(prediction.confidence)
        return True

    def undo_last(self) -> Optional[str]:
        """Remove the last token (backspace).

        Returns
            Optional[str] -> the removed token, or None if empty

        >>> d = DraftBuffer()
        >>> _ = d.add(Prediction("hello", 0.9, 5.0))
        >>> d.undo_last(), d.undo_last()
        ('hello', None)
        """
        if not self.tokens:
            return None
        self.confidences.pop()
        return self.tokens.pop()

    def clear(self) -> None:
        """Discard the whole draft (the 'Clear' button).  Returns None."""
        self.tokens.clear()
        self.confidences.clear()

    def average_confidence(self) -> float:
        """Returns float -> mean confidence of the draft, 0.0 if empty.

        >>> d = DraftBuffer()
        >>> _ = d.add(Prediction("a", 0.8, 1.0)), d.add(Prediction("b", 1.0, 1.0))
        >>> d.average_confidence()
        0.9
        """
        return round(sum(self.confidences) / len(self.confidences), 4) if self.confidences else 0.0

    def confirm(self) -> tuple[str, float]:
        """The 'Send' button: return the final text and empty the buffer.

        Returns
            tuple[str, float] -> (text, average confidence), e.g. ('hello how are you', 0.9312);
                                 ('', 0.0) when there is nothing to send

        >>> d = DraftBuffer(); _ = d.add(Prediction("hello", 0.9, 5.0))
        >>> d.confirm(), d.is_empty
        (('hello', 0.9), True)
        """
        result = (self.text, self.average_confidence())
        self.clear()
        return result


class SignRecognitionEngine:
    """Wires camera -> extractor -> classifier -> draft (FR-01, FR-02).

    Parameter -> Datatype | Format | Example
        camera     -> CameraFeed            | opened camera                     | CameraFeed(...)
        extractor  -> LandmarkExtractor     | normaliser / lighting check       | LandmarkExtractor
        classifier -> SignClassifier        | trained model                     | SignClassifier()
        draft      -> DraftBuffer           | where accepted signs go           | DraftBuffer()
        logger     -> Optional[EventLogger] | receives lighting / camera events | EventLogger()
    """

    def __init__(self, camera: CameraFeed, extractor: LandmarkExtractor, classifier: SignClassifier,
                 draft: DraftBuffer, logger: Optional[EventLogger] = None) -> None:
        self.camera = camera
        self.extractor = extractor
        self.classifier = classifier
        self.draft = draft
        self.logger = logger
        self.lighting_warning = False

    def process_segment(self, frames: list[LandmarkFrame]) -> Optional[Prediction]:
        """Turn the frames of ONE sign (hand raised -> hand lowered) into a prediction.
        Averages the per-frame features, classifies, and times the whole pipeline.

        Parameters
            frames -> list[LandmarkFrame] | consecutive frames with a visible hand
        Returns
            Optional[Prediction] -> None if no frame had a usable hand;
                                    latency_ms covers extraction + classification

        >>> eng = SignRecognitionEngine(
        ...     CameraFeed(), LandmarkExtractor(), SignClassifier(), DraftBuffer()
        ... )
        >>> eng.process_segment([]) is None
        True
        """
        t0 = time.perf_counter()
        feats = [f for f in map(self.extractor.extract, frames) if f is not None]
        if not feats:
            return None
        mean_brightness = sum(fr.brightness for fr in frames) / len(frames)
        self.lighting_warning = self.extractor.is_poor_lighting(mean_brightness)
        if self.lighting_warning and self.logger:
            self.logger.warning(
                "CAMERA",
                f"Poor Lighting Detected (mean brightness {mean_brightness:.0f})",
            )
        pred = self.classifier.predict([sum(c) / len(c) for c in zip(*feats)])
        return replace(pred, latency_ms=(time.perf_counter() - t0) * 1000.0)

    def run(self, max_frames: int = 2000) -> list[Prediction]:
        """Consume the camera until it is empty: split the stream into signs at every
        'no hand' gap, classify each, and push confident ones into the draft.

        Parameters
            max_frames -> int | safety limit on frames read | 2000
        Returns
            list[Prediction] -> every prediction made (accepted or not), in order

        >>> from isharalink.config import LANDMARKS_CSV
        >>> cam = CameraFeed(LANDMARKS_CSV, seed=1); _ = cam.open()
        >>> ext, clf = LandmarkExtractor(), SignClassifier()
        >>> clf.train_from_csv(LANDMARKS_CSV, ext)
        115
        >>> eng = SignRecognitionEngine(cam, ext, clf, DraftBuffer())
        >>> for w in ["hello", "help"]: _ = cam.queue_sign(w, split="test")
        >>> [p.label for p in eng.run()], eng.draft.text
        (['hello', 'help'], 'hello help')
        """
        predictions: list[Prediction] = []
        segment: list[LandmarkFrame] = []
        for _ in range(max_frames):
            if not self.camera.has_pending():
                break
            frame = self.camera.read()
            if frame is not None:
                segment.append(frame)
                continue
            if segment:
                self._finish(segment, predictions)
                segment = []
        if segment:
            self._finish(segment, predictions)
        return predictions

    def _finish(self, segment: list[LandmarkFrame], predictions: list[Prediction]) -> None:
        pred = self.process_segment(segment)
        if pred is not None:
            predictions.append(pred)
            if not self.draft.add(pred) and self.logger:
                self.logger.info(
                    "ENGINE",
                    f"rejected low-confidence sign '{pred.label}' ({pred.confidence:.2f})",
                )
