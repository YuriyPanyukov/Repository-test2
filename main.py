"""Консольная демонстрация: интерфейс -> сервис -> DAO -> SQLite."""
from dao import MovieDAO, StatsDAO
from database import get_connection
from services.movie_service import MovieService


def main():
    connection = get_connection()
    service = MovieService(MovieDAO(connection), StatsDAO(connection), connection)

    print("=== Все фильмы ===")
    for movie in service.search_movies():
        print(movie)

    print("\n=== Добавление, изменение и удаление ===")
    movie = service.add_movie("Тестовый фильм", 100, 7.5)
    print(service.change_status(movie["id"], 2)["message"])
    print(service.delete_movie(movie["id"], confirmed=True)["message"])

    print("\n=== Статистика ===")
    for name, value in service.get_statistics().items():
        print(f"{name}: {value}")
    connection.close()


if __name__ == "__main__":
    main()
