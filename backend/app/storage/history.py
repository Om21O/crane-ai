from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from threading import Lock

from app.models import AlignmentPayload


class AlignmentHistoryStore:
    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)
        self._lock = Lock()
        self._conn: sqlite3.Connection | None = None

    def init(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.execute(
            """
            CREATE TABLE IF NOT EXISTS alignment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                phase INTEGER NOT NULL,
                status TEXT NOT NULL,
                distance REAL NOT NULL,
                dx REAL NOT NULL,
                dy REAL NOT NULL,
                payload_json TEXT NOT NULL
            )
            """
        )
        self._conn.commit()

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None

    def insert(self, payload: AlignmentPayload) -> None:
        if self._conn is None:
            return
        data = payload.model_dump()
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO alignment_history (
                    timestamp, phase, status, distance, dx, dy, payload_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    float(data.get("timestamp") or 0.0),
                    int(data.get("phase") or 1),
                    str(data.get("status") or "SEARCHING"),
                    float(data.get("distance") or 0.0),
                    float(data.get("dx") or 0.0),
                    float(data.get("dy") or 0.0),
                    json.dumps(data),
                ),
            )
            self._conn.commit()

    def fetch_recent(self, limit: int = 100) -> list[dict]:
        if self._conn is None:
            return []
        with self._lock:
            rows = self._conn.execute(
                """
                SELECT payload_json
                FROM alignment_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (max(1, min(limit, 5000)),),
            ).fetchall()
        return [json.loads(row[0]) for row in rows]
