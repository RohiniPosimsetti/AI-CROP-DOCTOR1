"""SQLite persistence helpers for farmer accounts."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any
import uuid

from src.prediction_store import connect


def initialize_farmer_store(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with connect(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS farmers (
                id TEXT PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                mobile_number TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                )
            )
            """
        )


def create_farmer(
    database_path: Path,
    *,
    full_name: str,
    email: str,
    mobile_number: str,
    password_hash: str,
) -> str | None:
    farmer_id = str(uuid.uuid4())
    try:
        with connect(database_path) as connection:
            connection.execute(
                """
                INSERT INTO farmers (id, full_name, email, mobile_number, password_hash)
                VALUES (?, ?, ?, ?, ?)
                """,
                (farmer_id, full_name, email, mobile_number, password_hash),
            )
    except sqlite3.IntegrityError as error:
        if "farmers.email" in str(error).lower() or "unique constraint" in str(error).lower():
            return None
        raise
    return farmer_id


def get_farmer_by_email(database_path: Path, email: str) -> dict[str, Any] | None:
    with connect(database_path) as connection:
        row = connection.execute(
            "SELECT * FROM farmers WHERE email = ? COLLATE NOCASE",
            (email,),
        ).fetchone()
    return dict(row) if row is not None else None


def get_farmer_by_id(database_path: Path, farmer_id: str) -> dict[str, Any] | None:
    with connect(database_path) as connection:
        row = connection.execute(
            """
            SELECT id, full_name, email, mobile_number, created_at
            FROM farmers WHERE id = ?
            """,
            (farmer_id,),
        ).fetchone()
    return dict(row) if row is not None else None
