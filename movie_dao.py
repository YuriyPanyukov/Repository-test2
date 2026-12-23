"""DAO фильмов. Транзакциями управляет вызывающий код."""
from dataclasses import asdict

from models import Movie

FIELDS = "id, title, duration, rating, status_id"


class MovieDAO:
    def __init__(self, connection):
        self.connection = connection
        # LIKE и NOCASE в SQLite не учитывают регистр только для латиницы
        connection.create_function("casefold", 1, str.casefold)

    def getAll(self):
        rows = self.connection.execute(f"SELECT {FIELDS} FROM movies ORDER BY id")
        return [asdict(Movie(**dict(row))) for row in rows]

    def getById(self, movie_id):
        row = self.connection.execute(
            f"SELECT {FIELDS} FROM movies WHERE id = ?", (movie_id,)
        ).fetchone()
        return asdict(Movie(**dict(row))) if row else None

    def insert(self, movie):
        cursor = self.connection.execute(
            "INSERT INTO movies (title, duration, rating, status_id) "
            "VALUES (:title, :duration, :rating, :status_id)", movie)
        return cursor.lastrowid

    def update(self, movie):
        cursor = self.connection.execute(
            "UPDATE movies SET title = :title, duration = :duration, "
            "rating = :rating, status_id = :status_id WHERE id = :id", movie)
        return cursor.rowcount > 0

    def delete(self, movie_id):
        cursor = self.connection.execute(
            "DELETE FROM movies WHERE id = ?", (movie_id,))
        return cursor.rowcount > 0

    def search_movies(self, query="", genre_id=None, status_id=None,
                      min_rating=None, max_rating=None,
                      sort_by="title", sort_order="ASC"):
        if sort_by not in {"title", "rating", "duration"}:
            raise ValueError("Недопустимое поле сортировки")
        if sort_order not in {"ASC", "DESC"}:
            raise ValueError("Недопустимое направление сортировки")
        sql = f"SELECT {FIELDS} FROM movies WHERE instr(casefold(title), ?) > 0"
        params = [query.casefold()]
        for condition, value in (
            ("status_id = ?", status_id),
            ("rating >= ?", min_rating),
            ("rating <= ?", max_rating),
            ("id IN (SELECT movie_id FROM movie_genres WHERE genre_id = ?)",
             genre_id),
        ):
            if value is not None:
                sql += f" AND {condition}"
                params.append(value)
        sql += f" ORDER BY {sort_by} {sort_order}"
        return [asdict(Movie(**dict(row)))
                for row in self.connection.execute(sql, params)]
