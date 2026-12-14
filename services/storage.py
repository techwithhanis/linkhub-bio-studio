"""SQLite storage for LinkHub Bio profile, links, and click analytics."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Dict, Iterator, List, Optional


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class BioStorage:
    """SQLite persistence for LinkHub Bio Studio."""

    def __init__(self, db_path: str = "linkhub.db") -> None:
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._conn() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    handle TEXT NOT NULL,
                    display_name TEXT NOT NULL,
                    bio TEXT NOT NULL,
                    theme TEXT NOT NULL DEFAULT 'neon-dark',
                    avatar_url TEXT NOT NULL DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    badge TEXT NOT NULL DEFAULT '',
                    enabled INTEGER NOT NULL DEFAULT 1,
                    sort_order INTEGER NOT NULL DEFAULT 0,
                    clicks INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS click_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    link_id INTEGER NOT NULL,
                    referer TEXT NOT NULL DEFAULT '',
                    user_agent TEXT NOT NULL DEFAULT '',
                    clicked_at TEXT NOT NULL,
                    FOREIGN KEY (link_id) REFERENCES links(id) ON DELETE CASCADE
                );
                """
            )
            existing = conn.execute("SELECT id FROM profile WHERE id = 1").fetchone()
            if not existing:
                conn.execute(
                    """
                    INSERT INTO profile (id, handle, display_name, bio, theme, avatar_url)
                    VALUES (1, 'techwithhanish', 'TechWithHanish', 'Developer, Creator & Open-Source Builder', 'neon-dark', '')
                    """
                )

    def get_profile(self) -> Dict[str, Any]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM profile WHERE id = 1").fetchone()
            return dict(row)

    def update_profile(
        self,
        handle: str,
        display_name: str,
        bio: str,
        theme: str = "neon-dark",
        avatar_url: str = "",
    ) -> Dict[str, Any]:
        clean_theme = theme if theme in {"neon-dark", "glass", "minimal-light"} else "neon-dark"
        with self._conn() as conn:
            conn.execute(
                """
                UPDATE profile
                SET handle = ?, display_name = ?, bio = ?, theme = ?, avatar_url = ?
                WHERE id = 1
                """,
                (handle.strip() or "techwithhanish", display_name.strip() or "TechWithHanish", bio.strip(), clean_theme, avatar_url.strip()),
            )
        return self.get_profile()

    def list_links(self, enabled_only: bool = False) -> List[Dict[str, Any]]:
        query = "SELECT * FROM links"
        if enabled_only:
            query += " WHERE enabled = 1"
        query += " ORDER BY sort_order ASC, id DESC"
        with self._conn() as conn:
            rows = conn.execute(query).fetchall()
            return [dict(r) for r in rows]

    def create_link(self, title: str, url: str, badge: str = "", sort_order: int = 0) -> Dict[str, Any]:
        now = utc_now_iso()
        with self._conn() as conn:
            cur = conn.execute(
                """
                INSERT INTO links (title, url, badge, enabled, sort_order, clicks, created_at)
                VALUES (?, ?, ?, 1, ?, 0, ?)
                """,
                (title.strip(), url.strip(), badge.strip(), sort_order, now),
            )
            link_id = cur.lastrowid
            row = conn.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
            return dict(row)

    def get_link(self, link_id: int) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM links WHERE id = ?", (link_id,)).fetchone()
            return dict(row) if row else None

    def toggle_link(self, link_id: int) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT enabled FROM links WHERE id = ?", (link_id,)).fetchone()
            if not row:
                return None
            new_state = 0 if row["enabled"] else 1
            conn.execute("UPDATE links SET enabled = ? WHERE id = ?", (new_state, link_id))
        return self.get_link(link_id)

    def delete_link(self, link_id: int) -> bool:
        with self._conn() as conn:
            cur = conn.execute("DELETE FROM links WHERE id = ?", (link_id,))
            return cur.rowcount > 0

    def record_click(self, link_id: int, referer: str = "", user_agent: str = "") -> Optional[str]:
        now = utc_now_iso()
        with self._conn() as conn:
            row = conn.execute("SELECT url, enabled FROM links WHERE id = ?", (link_id,)).fetchone()
            if not row or not row["enabled"]:
                return None
            conn.execute("UPDATE links SET clicks = clicks + 1 WHERE id = ?", (link_id,))
            conn.execute(
                "INSERT INTO click_events (link_id, referer, user_agent, clicked_at) VALUES (?, ?, ?, ?)",
                (link_id, referer[:255], user_agent[:255], now),
            )
            return str(row["url"])

    def analytics_summary(self) -> Dict[str, Any]:
        with self._conn() as conn:
            total_clicks = conn.execute("SELECT COALESCE(SUM(clicks), 0) AS c FROM links").fetchone()["c"]
            by_day_rows = conn.execute(
                """
                SELECT substr(clicked_at, 1, 10) AS day, COUNT(*) AS clicks
                FROM click_events
                GROUP BY substr(clicked_at, 1, 10)
                ORDER BY day DESC
                LIMIT 14
                """
            ).fetchall()
            recent_rows = conn.execute(
                """
                SELECT ce.id, l.title, ce.referer, ce.clicked_at
                FROM click_events ce
                JOIN links l ON l.id = ce.link_id
                ORDER BY ce.id DESC
                LIMIT 25
                """
            ).fetchall()
            return {
                "total_clicks": total_clicks,
                "daily": [dict(r) for r in by_day_rows],
                "recent_events": [dict(r) for r in recent_rows],
            }
