"""
Точка входа в программу. Содержит функцию взаимодействия с пользователем.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from aircraft import Aircraft  # noqa: E402
from api import AircraftAPI  # noqa: E402
from storage import JSONSaver  # noqa: E402
from utils import get_top_n  # noqa: E402
from utils import (  # noqa: E402
    filter_by_origin_country,
    print_aircraft,
    sort_by_altitude,
)


def user_interaction() -> None:
    """
    Функция для взаимодействия с пользователем через консоль.
    """
    print("=== Программа сбора данных о самолетах ===")

    # Инициализация API и хранилища
    api = AircraftAPI()
    # По умолчанию используем JSON-хранилище, можно добавить выбор
    storage = JSONSaver("aircraft.json")
    # storage = CSVSaver("aircraft.csv")  # альтернатива

    # Основной цикл
    while True:
        print("\nВыберите действие:")
        print("1. Получить данные о самолетах в стране и сохранить")
        print("2. Вывести топ N самолетов по высоте")
        print("3. Найти самолеты по стране регистрации")
        print("4. Выход")

        choice = input("Ваш выбор: ").strip()

        if choice == "1":
            country = input("Введите название страны (например, Russia): ").strip()
            if not country:
                print("Название страны не может быть пустым.")
                continue

            print(f"Запрашиваю данные для страны '{country}'...")
            aircraft_data = api.get_aircraft_by_country(country)

            if not aircraft_data:
                print("Не удалось получить данные о самолетах.")
                continue

            # Преобразуем в объекты Aircraft
            aircraft_objects = []
            for data in aircraft_data:
                try:
                    a = Aircraft(
                        callsign=data["callsign"],
                        origin_country=data["origin_country"],
                        velocity=data["velocity"],
                        altitude=data["altitude"],
                    )
                    aircraft_objects.append(a)
                except (TypeError, ValueError) as e:
                    print(f"Пропущен некорректный объект: {e}")

            print(f"Получено {len(aircraft_objects)} самолетов. Сохраняю...")
            for a in aircraft_objects:
                storage.add_aircraft(a)
            print("Готово.")

        elif choice == "2":
            try:
                n = int(input("Введите количество самолетов для топа (N): "))
                if n <= 0:
                    print("N должно быть положительным числом.")
                    continue
            except ValueError:
                print("Некорректный ввод. Введите целое число.")
                continue

            # Получаем все самолеты из хранилища
            all_aircraft = storage.get_aircraft()
            if not all_aircraft:
                print("В хранилище нет данных.")
                continue

            # Сортируем по убыванию высоты и берем топ N
            sorted_asc = sort_by_altitude(all_aircraft, reverse=True)
            top = get_top_n(sorted_asc, n)
            print(f"\nТоп {n} самолетов по высоте:")
            print_aircraft(top)

        elif choice == "3":
            filter_input = input(
                "Введите названия стран для фильтрации (через пробел): "
            ).strip()
            filter_words = filter_input.split() if filter_input else []

            # Получаем все самолеты из хранилища
            all_aircraft = storage.get_aircraft()
            if not all_aircraft:
                print("В хранилище нет данных.")
                continue

            filtered = filter_by_origin_country(all_aircraft, filter_words)
            if not filtered:
                print("Нет самолетов с указанными странами регистрации.")
            else:
                print(f"\nНайдено {len(filtered)} самолетов:")
                print_aircraft(filtered)

        elif choice == "4":
            print("Выход из программы.")
            break

        else:
            print("Неверный выбор, попробуйте снова.")


if __name__ == "__main__":
    user_interaction()
