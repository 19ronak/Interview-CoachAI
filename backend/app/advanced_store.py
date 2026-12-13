from __future__ import annotations

from backend.app.store import _connect, init_db


def init_advanced_db() -> None:
    init_db()
    with _connect() as connection:
        connection.execute("CREATE TABLE IF NOT EXISTS profiles (id INTEGER PRIMARY KEY CHECK (id = 1), display_name TEXT NOT NULL DEFAULT '', target_role TEXT NOT NULL DEFAULT '', experience_level TEXT NOT NULL DEFAULT '', preferred_language TEXT NOT NULL DEFAULT 'English', theme TEXT NOT NULL DEFAULT 'light')")


def get_profile() -> dict[str, str | int]:
    init_advanced_db()
    with _connect() as connection:
        row = connection.execute("SELECT * FROM profiles WHERE id = 1").fetchone()
    return dict(row) if row else {"id": 1, "display_name": "", "target_role": "", "experience_level": "", "preferred_language": "English", "theme": "light"}


def save_profile(values: dict[str, object]) -> dict[str, str | int]:
    init_advanced_db()
    allowed = {key: str(values.get(key, ""))[:200] for key in ("display_name", "target_role", "experience_level", "preferred_language", "theme")}
    with _connect() as connection:
        connection.execute(
            "INSERT INTO profiles(id, display_name, target_role, experience_level, preferred_language, theme) VALUES (1, ?, ?, ?, ?, ?) "
            "ON CONFLICT(id) DO UPDATE SET display_name=excluded.display_name, target_role=excluded.target_role, "
            "experience_level=excluded.experience_level, preferred_language=excluded.preferred_language, theme=excluded.theme",
            tuple(allowed[key] for key in ("display_name", "target_role", "experience_level", "preferred_language", "theme")),
        )
    return get_profile()


init_advanced_db()
