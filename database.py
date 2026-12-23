import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent
DB_PATH = ROOT / "movies.db"


def get_connection(path=DB_PATH):
    """Открывает соединение и при первом запуске создаёт таблицы."""
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    if not connection.execute(
            "SELECT 1 FROM sqlite_master WHERE name = 'movies'").fetchone():
        connection.executescript((ROOT / "init.sql").read_text(encoding="utf-8"))
    return connection
