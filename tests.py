"""Тесты DAO-слоя на временной базе в памяти."""
import unittest

from dao import MovieDAO, StatsDAO
from database import get_connection


class DAOTests(unittest.TestCase):
    def setUp(self):
        self.connection = get_connection(":memory:")
        self.connection.execute("DELETE FROM movies")
        self.movies = MovieDAO(self.connection)
        self.stats = StatsDAO(self.connection)
        self.data = {"title": "Солярис", "duration": 167,
                     "rating": 9.0, "status_id": 1}

    def tearDown(self):
        self.connection.close()

    def test_get_all_empty(self):
        self.assertEqual(self.movies.getAll(), [])

    def test_insert_get_update_delete(self):
        movie_id = self.movies.insert(self.data)
        movie = self.movies.getById(movie_id)
        movie["title"] = "Сталкер"
        self.assertTrue(self.movies.update(movie))
        self.assertEqual(self.movies.getById(movie_id)["title"], "Сталкер")
        self.assertTrue(self.movies.delete(movie_id))
        self.assertIsNone(self.movies.getById(movie_id))

    def test_search_ignores_case(self):
        self.movies.insert(self.data)
        self.assertEqual(len(self.movies.search_movies("СОЛЯ")), 1)

    def test_summary_stats(self):
        self.movies.insert(self.data)
        self.assertEqual(self.stats.getCollectionSummaryStats(),
                         {"total_count": 1, "average_rating": 9.0})


if __name__ == "__main__":
    unittest.main()
