"""SQLite repository for risk records."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from .models import Risk


class RiskRepository:
    """Handles persistence of risk data."""

    def __init__(self, db_path: str = "risk_platform.db") -> None:
        self.db_path = Path(db_path)
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS risks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    owner TEXT NOT NULL,
                    probability INTEGER NOT NULL,
                    impact INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    tags TEXT NOT NULL,
                    mitigation_plan TEXT NOT NULL,
                    due_date TEXT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def add(self, risk: Risk) -> Risk:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO risks (
                    id, title, description, category, owner,
                    probability, impact, status, tags, mitigation_plan,
                    due_date, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    risk.id,
                    risk.title,
                    risk.description,
                    risk.category,
                    risk.owner,
                    risk.probability,
                    risk.impact,
                    risk.status,
                    json.dumps(risk.tags),
                    risk.mitigation_plan,
                    risk.due_date,
                    risk.created_at,
                    risk.updated_at,
                ),
            )
        return risk

    def get(self, risk_id: str) -> Risk | None:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM risks WHERE id = ?", (risk_id,)).fetchone()
        if row is None:
            return None
        return self._row_to_risk(row)

    def list(
        self,
        *,
        status: str | None = None,
        category: str | None = None,
        owner: str | None = None,
        search: str | None = None,
    ) -> list[Risk]:
        query = "SELECT * FROM risks WHERE 1 = 1"
        params: list[object] = []
        if status:
            query += " AND status = ?"
            params.append(status)
        if category:
            query += " AND category = ?"
            params.append(category)
        if owner:
            query += " AND owner = ?"
            params.append(owner)
        if search:
            query += " AND (title LIKE ? OR description LIKE ?)"
            wildcard = f"%{search}%"
            params.extend([wildcard, wildcard])
        query += " ORDER BY updated_at DESC"

        with self._connect() as connection:
            rows = connection.execute(query, tuple(params)).fetchall()
        return [self._row_to_risk(row) for row in rows]

    def update(self, risk: Risk) -> bool:
        with self._connect() as connection:
            cursor = connection.execute(
                """
                UPDATE risks
                SET
                    title = ?,
                    description = ?,
                    category = ?,
                    owner = ?,
                    probability = ?,
                    impact = ?,
                    status = ?,
                    tags = ?,
                    mitigation_plan = ?,
                    due_date = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    risk.title,
                    risk.description,
                    risk.category,
                    risk.owner,
                    risk.probability,
                    risk.impact,
                    risk.status,
                    json.dumps(risk.tags),
                    risk.mitigation_plan,
                    risk.due_date,
                    risk.updated_at,
                    risk.id,
                ),
            )
        return cursor.rowcount > 0

    def delete(self, risk_id: str) -> bool:
        with self._connect() as connection:
            cursor = connection.execute("DELETE FROM risks WHERE id = ?", (risk_id,))
        return cursor.rowcount > 0

    @staticmethod
    def _row_to_risk(row: sqlite3.Row) -> Risk:
        return Risk(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            category=row["category"],
            owner=row["owner"],
            probability=row["probability"],
            impact=row["impact"],
            status=row["status"],
            tags=json.loads(row["tags"]),
            mitigation_plan=row["mitigation_plan"],
            due_date=row["due_date"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
