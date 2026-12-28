"""Profile-backed exposure and self-rating records for Explore Graph."""

import sqlite3
from time import monotonic

from . import profile

LANGUAGE = "en"
DICTIONARY = "oewn:2026"
RATING_COLUMNS = {
    "missed": "missed_count",
    "not_sure": "not_sure_count",
    "partly": "partly_count",
    "got_it": "got_it_count",
}


def path(root):
    return root / "learning" / "explore-en-oewn-2026.sqlite3"


class Store:
    """Keep profile progress in indexed rows so each word update stays small."""

    def __init__(self, root):
        self.root = root
        self.current = None
        self.started = None
        self.path = path(root)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            self.db = sqlite3.connect(self.path, timeout=10)
        except sqlite3.Error as error:
            raise ValueError(f"Cannot open Explore Graph progress database: {error}") from error
        try:
            self.db.row_factory = sqlite3.Row
            self._initialize()
        except Exception:
            self.db.close()
            raise

    def _initialize(self):
        try:
            with profile.lock(self.root), self.db:
                self.db.execute("PRAGMA foreign_keys=ON")
                self.db.execute("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
                self.db.execute("""CREATE TABLE IF NOT EXISTS words (
                    spelling TEXT PRIMARY KEY,
                    first_opened TEXT NOT NULL,
                    last_opened TEXT NOT NULL,
                    open_count INTEGER NOT NULL DEFAULT 0,
                    seconds_viewed REAL NOT NULL DEFAULT 0
                )""")
                self.db.execute("""CREATE TABLE IF NOT EXISTS meanings (
                    spelling TEXT NOT NULL,
                    sense_id TEXT NOT NULL,
                    test_count INTEGER NOT NULL DEFAULT 0,
                    last_tested TEXT,
                    last_rating TEXT,
                    missed_count INTEGER NOT NULL DEFAULT 0,
                    not_sure_count INTEGER NOT NULL DEFAULT 0,
                    partly_count INTEGER NOT NULL DEFAULT 0,
                    got_it_count INTEGER NOT NULL DEFAULT 0,
                    PRIMARY KEY (spelling, sense_id),
                    FOREIGN KEY (spelling) REFERENCES words(spelling) ON DELETE CASCADE
                )""")
                metadata = dict(self.db.execute("SELECT key, value FROM metadata"))
                if not metadata:
                    self.db.executemany("INSERT INTO metadata(key, value) VALUES (?, ?)", (
                        ("schema", "1"), ("language", LANGUAGE), ("dictionary", DICTIONARY),
                    ))
                elif metadata != {"schema": "1", "language": LANGUAGE, "dictionary": DICTIONARY}:
                    raise ValueError(f"Unsupported Explore Graph progress database: {self.path}")
        except sqlite3.Error as error:
            raise ValueError(f"Cannot open Explore Graph progress database: {error}") from error

    def _write(self, action):
        try:
            with profile.lock(self.root), self.db:
                action()
        except sqlite3.Error as error:
            raise ValueError(f"Cannot save Explore Graph progress: {error}") from error

    def elapsed(self):
        return monotonic() - self.started if self.started is not None else 0.0

    def checkpoint(self):
        """Save only the interval since the last successful write."""
        if self.started is None:
            return
        now = monotonic()
        seconds = now - self.started
        if seconds > 0:
            self._write(lambda: self.db.execute(
                "UPDATE words SET seconds_viewed=seconds_viewed+? WHERE spelling=?",
                (seconds, self.current)))
            self.started = now

    def pause(self):
        """Exclude time in the search, branch picker and recall screens."""
        self.checkpoint()
        self.started = None

    def show(self, position):
        """All meanings share one visit and timer for this spelling."""
        if position.word == self.current:
            if self.started is None:
                self.started = monotonic()
            return

        self.pause()

        def action():
            stamp = profile.now()
            self.db.execute("""INSERT INTO words(spelling, first_opened, last_opened, open_count)
                VALUES (?, ?, ?, 1)
                ON CONFLICT(spelling) DO UPDATE SET
                    last_opened=excluded.last_opened, open_count=words.open_count+1""",
                (position.word, stamp, stamp))

        self._write(action)
        self.current = position.word
        self.started = monotonic()

    def rate(self, spelling, sense, rating):
        if rating not in RATING_COLUMNS:
            raise ValueError(f"Unknown Explore Graph self-rating: {rating}")
        stamp = profile.now()
        column = RATING_COLUMNS[rating]

        def action():
            query = (f"INSERT INTO meanings(spelling, sense_id, test_count, last_tested, last_rating, {column}) "
                     "VALUES (?, ?, 1, ?, ?, 1) "
                     "ON CONFLICT(spelling, sense_id) DO UPDATE SET "
                     "test_count=meanings.test_count+1, last_tested=excluded.last_tested, "
                     f"last_rating=excluded.last_rating, {column}=meanings.{column}+1")
            self.db.execute(query, (spelling, sense, stamp, rating))

        self._write(action)

    def coverage(self, total):
        try:
            explored = self.db.execute("SELECT COUNT(*) FROM words").fetchone()[0]
        except sqlite3.Error as error:
            raise ValueError(f"Cannot read Explore Graph progress: {error}") from error
        return explored, explored * 100 / total if total else 0.0

    def exposure_status(self, spelling):
        """Return the spelling-wide New/Seen state from the profile's words table."""
        try:
            row = self.db.execute(
                "SELECT open_count, seconds_viewed FROM words WHERE spelling=?", (spelling,)
            ).fetchone()
        except sqlite3.Error as error:
            raise ValueError(f"Cannot read Explore Graph progress: {error}") from error
        return ("seen", row) if row is not None else ("new", None)

    def status(self, spelling, sense):
        try:
            row = self.db.execute("""
                SELECT w.open_count, w.seconds_viewed, m.test_count, m.last_rating
                FROM words AS w LEFT JOIN meanings AS m
                  ON w.spelling=m.spelling AND m.sense_id=?
                WHERE w.spelling=?""", (sense, spelling)).fetchone()
        except sqlite3.Error as error:
            raise ValueError(f"Cannot read Explore Graph progress: {error}") from error
        if row is None:
            return "new", None
        rating = row["last_rating"]
        return (rating if rating in RATING_COLUMNS else "explored"), row

    def close(self):
        try:
            self.pause()
        finally:
            self.db.close()


def duration(seconds):
    seconds = int(round(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}h {minutes}m {seconds}s"
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"
