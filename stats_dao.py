"""DAO справочников, связей и статистики."""
from dataclasses import asdict

from models import (CollectionSummaryDTO, GenreReportDTO, PersonStatsDTO,
                    StatusReportDTO)


class StatsDAO:
    def __init__(self, connection):
        self.connection = connection

    def _rows(self, sql, params=()):
        return [dict(row) for row in self.connection.execute(sql, params)]

    def status_exists(self, status_id):
        return bool(self._rows(
            "SELECT id FROM statuses WHERE id = ?", (status_id,)))

    def exists_ids(self, table, ids):
        if table not in {"genres", "persons"}:
            raise ValueError("Недопустимая таблица")
        ids = {int(i) for i in ids}
        if not ids:
            return True
        marks = ", ".join("?" * len(ids))
        found = self._rows(
            f"SELECT id FROM {table} WHERE id IN ({marks})", tuple(ids))
        return len(found) == len(ids)

    def get_movie_links(self, movie_id):
        genres = self._rows(
            "SELECT genre_id FROM movie_genres WHERE movie_id = ?", (movie_id,))
        persons = self._rows(
            "SELECT person_id, role FROM movie_persons WHERE movie_id = ?",
            (movie_id,))
        return {
            "genre_ids": [g["genre_id"] for g in genres],
            "persons": [(p["person_id"], p["role"]) for p in persons],
        }

    def replace_movie_links(self, movie_id, genre_ids, persons):
        for table in ("movie_genres", "movie_persons"):
            self.connection.execute(
                f"DELETE FROM {table} WHERE movie_id = ?", (movie_id,))
        self.connection.executemany(
            "INSERT INTO movie_genres (movie_id, genre_id) VALUES (?, ?)",
            [(movie_id, g) for g in genre_ids])
        self.connection.executemany(
            "INSERT INTO movie_persons (movie_id, person_id, role) "
            "VALUES (?, ?, ?)",
            [(movie_id, pid, role) for pid, role in persons])

    def getCollectionSummaryStats(self):
        row = self._rows(
            "SELECT COUNT(id) AS total_count, "
            "ROUND(AVG(rating), 2) AS average_rating FROM movies")[0]
        return asdict(CollectionSummaryDTO(**row))

    def getTopMoviePersonsByRole(self, role, limit):
        rows = self._rows("""
            SELECT p.full_name AS person_name,
                   COUNT(mp.movie_id) AS movies_count,
                   ROUND(AVG(m.rating), 2) AS average_rating
            FROM persons p
            JOIN movie_persons mp ON p.id = mp.person_id
            JOIN movies m ON mp.movie_id = m.id
            WHERE mp.role = ?
            GROUP BY p.id, p.full_name
            ORDER BY movies_count DESC, average_rating DESC
            LIMIT ?""", (role, limit))
        return [asdict(PersonStatsDTO(**r)) for r in rows]

    def getMoviesDistributionByStatus(self):
        rows = self._rows("""
            SELECT s.name AS status_name, COUNT(m.id) AS movies_count
            FROM statuses s
            LEFT JOIN movies m ON s.id = m.status_id
            GROUP BY s.id, s.name
            ORDER BY movies_count DESC, s.name""")
        return [asdict(StatusReportDTO(**r)) for r in rows]

    def getTopGenresReport(self, limit=5):
        rows = self._rows("""
            SELECT g.name AS genre_name,
                   COUNT(mg.movie_id) AS movies_count
            FROM genres g
            JOIN movie_genres mg ON g.id = mg.genre_id
            GROUP BY g.id, g.name
            ORDER BY movies_count DESC, g.name
            LIMIT ?""", (limit,))
        return [asdict(GenreReportDTO(**r)) for r in rows]
