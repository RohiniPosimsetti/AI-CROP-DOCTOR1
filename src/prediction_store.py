"""SQLite persistence helpers for crop prediction records."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


@contextmanager
def connect(database_path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS predictions (
                id TEXT PRIMARY KEY,
                farmer_id TEXT REFERENCES farmers(id) ON DELETE CASCADE,
                original_filename TEXT NOT NULL,
                image_path TEXT NOT NULL,
                mime_type TEXT NOT NULL DEFAULT 'image/jpeg',
                predicted_class TEXT,
                confidence REAL NOT NULL,
                confidence_threshold REAL NOT NULL DEFAULT 0.6,
                uncertain INTEGER NOT NULL CHECK (uncertain IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                )
            )
            """
        )
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(predictions)").fetchall()
        }
        if "farmer_id" not in columns:
            connection.execute(
                "ALTER TABLE predictions ADD COLUMN farmer_id TEXT REFERENCES farmers(id) ON DELETE CASCADE"
            )
        if "mime_type" not in columns:
            connection.execute(
                "ALTER TABLE predictions ADD COLUMN mime_type TEXT NOT NULL DEFAULT 'image/jpeg'"
            )
        if "confidence_threshold" not in columns:
            connection.execute(
                "ALTER TABLE predictions ADD COLUMN confidence_threshold REAL NOT NULL DEFAULT 0.6"
            )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_predictions_created_at
            ON predictions (created_at DESC)
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_predictions_farmer_created_at
            ON predictions (farmer_id, created_at DESC)
            """
        )


def create_prediction(
    database_path: Path,
    *,
    prediction_id: str,
    farmer_id: str | None = None,
    original_filename: str,
    image_path: str,
    mime_type: str,
    predicted_class: str | None,
    confidence: float,
    confidence_threshold: float,
    uncertain: bool,
) -> None:
    with connect(database_path) as connection:
        connection.execute(
            """
            INSERT INTO predictions (
                id, farmer_id, original_filename, image_path, mime_type,
                predicted_class, confidence, confidence_threshold, uncertain
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                prediction_id,
                farmer_id,
                original_filename,
                image_path,
                mime_type,
                predicted_class,
                confidence,
                confidence_threshold,
                int(uncertain),
            ),
        )


def get_prediction(
    database_path: Path,
    prediction_id: str,
    farmer_id: str | None = None,
) -> dict[str, Any] | None:
    query = "SELECT * FROM predictions WHERE id = ?"
    parameters: tuple[str, ...] = (prediction_id,)
    if farmer_id is not None:
        query += " AND farmer_id = ?"
        parameters += (farmer_id,)
    with connect(database_path) as connection:
        row = connection.execute(
            query,
            parameters,
        ).fetchone()
    return dict(row) if row is not None else None


def list_predictions(
    database_path: Path,
    limit: int = 100,
    farmer_id: str | None = None,
) -> list[dict[str, Any]]:
    if limit < 1:
        raise ValueError("limit must be at least 1.")
    with connect(database_path) as connection:
        query = """
            SELECT * FROM predictions
        """
        parameters: tuple[str | int, ...] = ()
        if farmer_id is not None:
            query += " WHERE farmer_id = ?"
            parameters += (farmer_id,)
        query += " ORDER BY created_at DESC LIMIT ?"
        parameters += (limit,)
        rows = connection.execute(query, parameters).fetchall()
    return [dict(row) for row in rows]


def get_summary(database_path: Path, farmer_id: str | None = None) -> dict[str, int]:
    query = """
        SELECT
            COUNT(*) AS total,
            COALESCE(SUM(
                CASE WHEN uncertain = 0 AND predicted_class LIKE '%healthy'
                THEN 1 ELSE 0 END
            ), 0) AS healthy,
            COALESCE(SUM(
                CASE WHEN uncertain = 0 AND predicted_class NOT LIKE '%healthy'
                THEN 1 ELSE 0 END
            ), 0) AS disease
        FROM predictions
    """
    parameters: tuple[str, ...] = ()
    if farmer_id is not None:
        query += " WHERE farmer_id = ?"
        parameters = (farmer_id,)
    with connect(database_path) as connection:
        row = connection.execute(query, parameters).fetchone()
    return {
        "total": int(row["total"]),
        "healthy": int(row["healthy"]),
        "disease": int(row["disease"]),
    }
