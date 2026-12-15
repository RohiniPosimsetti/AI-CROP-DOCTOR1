"""Persistent, conversation-scoped chat history stored in SQLite."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator


@contextmanager
def _connection(database_path: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path, timeout=10)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_chat_store(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with _connection(database_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('user', 'model')),
                content TEXT NOT NULL,
                language TEXT NOT NULL CHECK (language IN ('en', 'te')),
                created_at TEXT NOT NULL DEFAULT (
                    strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
                )
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_chat_messages_conversation
            ON chat_messages (conversation_id, id)
            """
        )


def get_chat_history(
    database_path: Path,
    conversation_id: str,
    limit: int = 100,
) -> list[dict[str, Any]]:
    if limit < 1:
        raise ValueError("limit must be at least 1.")
    with _connection(database_path) as connection:
        rows = connection.execute(
            """
            SELECT role, content, language, created_at
            FROM (
                SELECT id, role, content, language, created_at
                FROM chat_messages
                WHERE conversation_id = ?
                ORDER BY id DESC
                LIMIT ?
            )
            ORDER BY id ASC
            """,
            (conversation_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def save_chat_exchange(
    database_path: Path,
    conversation_id: str,
    user_message: str,
    assistant_message: str,
    language: str,
) -> None:
    with _connection(database_path) as connection:
        connection.executemany(
            """
            INSERT INTO chat_messages (conversation_id, role, content, language)
            VALUES (?, ?, ?, ?)
            """,
            (
                (conversation_id, "user", user_message, language),
                (conversation_id, "model", assistant_message, language),
            ),
        )


def clear_chat_history(database_path: Path, conversation_id: str) -> None:
    with _connection(database_path) as connection:
        connection.execute(
            "DELETE FROM chat_messages WHERE conversation_id = ?",
            (conversation_id,),
        )
