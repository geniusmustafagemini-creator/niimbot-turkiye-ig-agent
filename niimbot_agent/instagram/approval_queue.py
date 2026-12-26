"""Human-in-the-Loop (İnsan Onayı) içerik kuyruğu — SQLite kalıcı depolama."""

from __future__ import annotations

import sqlite3
import uuid
from pathlib import Path

from niimbot_agent.models import ApprovalStatus, ContentDraft


class ApprovalQueue:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS content_drafts (
                    id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    format TEXT NOT NULL,
                    title TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def enqueue(self, draft: ContentDraft) -> ContentDraft:
        draft_id = draft.id or f"draft_{uuid.uuid4().hex[:8]}"
        saved = draft.model_copy(update={"id": draft_id, "status": ApprovalStatus.PENDING})
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO content_drafts (id, status, format, title, payload_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    saved.id,
                    saved.status.value,
                    saved.format.value,
                    saved.title,
                    saved.model_dump_json(),
                    saved.created_at,
                ),
            )
        return saved

    def get(self, draft_id: str) -> ContentDraft | None:
        with self._connect() as conn:
            row = conn.execute("SELECT payload_json FROM content_drafts WHERE id = ?", (draft_id,)).fetchone()
        return ContentDraft.model_validate_json(row["payload_json"]) if row else None

    def list_drafts(self, status: ApprovalStatus | None = None) -> list[ContentDraft]:
        sql = "SELECT payload_json FROM content_drafts"
        params: tuple[str, ...] = ()
        if status is not None:
            sql += " WHERE status = ?"
            params = (status.value,)
        sql += " ORDER BY created_at DESC"
        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [ContentDraft.model_validate_json(r["payload_json"]) for r in rows]

    def update_status(
        self,
        draft_id: str,
        status: ApprovalStatus,
        reviewer_note: str | None = None,
        published_media_id: str | None = None,
    ) -> ContentDraft | None:
        draft = self.get(draft_id)
        if not draft:
            return None
        updated = draft.model_copy(
            update={
                "status": status,
                "reviewer_note": reviewer_note if reviewer_note is not None else draft.reviewer_note,
                "published_media_id": published_media_id or draft.published_media_id,
            }
        )
        with self._connect() as conn:
            conn.execute(
                "UPDATE content_drafts SET status = ?, payload_json = ? WHERE id = ?",
                (updated.status.value, updated.model_dump_json(), draft_id),
            )
        return updated

    def update_draft(self, draft: ContentDraft) -> ContentDraft:
        if not draft.id:
            raise ValueError("draft.id gerekli")
        with self._connect() as conn:
            conn.execute(
                "UPDATE content_drafts SET status = ?, title = ?, payload_json = ? WHERE id = ?",
                (draft.status.value, draft.title, draft.model_dump_json(), draft.id),
            )
        return draft
