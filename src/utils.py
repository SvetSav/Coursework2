"""
Вспомогательные функции для фильтрации, сортировки и вывода данных о самолетах.
"""

from typing import List, Optional

from aircraft import Aircraft


def filter_by_origin_country(
    aircraft_list: List[Aircraft], countries: List[str]
) -> List[Aircraft]:
    """
    Фильтрует список самолетов по стране регистрации.
    Если список countries пуст, возвращает все самолеты.
    """
    if not countries:
        return aircraft_list
    # Приводим к нижнему регистру для нечувствительности к регистру
    countries_lower = [c.lower() for c in countries]
    return [a for a in aircraft_list if a.origin_country.lower() in countries_lower]


def filter_by_altitude_range(
    aircraft_list: List[Aircraft], min_alt: Optional[float], max_alt: Optional[float]
) -> List[Aircraft]:
    """
    Фильтрует самолеты по диапазону высот.
    Если граница не указана (None), то соответствующее ограничение не применяется.
    """
    result = []
    for a in aircraft_list:
        if a.altitude is None:
            continue  # пропускаем самолеты без данных о высоте
        if min_alt is not None and a.altitude < min_alt:
            continue
        if max_alt is not None and a.altitude > max_alt:
            continue
        result.append(a)
    return result


def sort_by_altitude(
    aircraft_list: List[Aircraft], reverse: bool = False
) -> List[Aircraft]:
    """
    Сортирует самолеты по высоте (по возрастанию, если reverse=False).
    """
    return sorted(aircraft_list, reverse=reverse)


def get_top_n(aircraft_list: List[Aircraft], n: int) -> List[Aircraft]:
    """
    Возвращает первые n элементов списка (предполагается, что список уже отсортирован).
    """
    return aircraft_list[:n]


def print_aircraft(aircraft_list: List[Aircraft]) -> None:
    """
    Красивый вывод списка самолетов в консоль.
    """
    if not aircraft_list:
        print("Нет самолетов для отображения.")
        return

    # Заголовок таблицы
    print(f"{'Позывной':<10} {'Страна':<20} {'Скорость (м/с)':<15} {'Высота (м)':<10}")
    print("-" * 60)
    for a in aircraft_list:
        vel = f"{a.velocity:.1f}" if a.velocity is not None else "N/A"
        alt = f"{a.altitude:.1f}" if a.altitude is not None else "N/A"
        print(f"{a.callsign:<10} {a.origin_country:<20} {vel:<15} {alt:<10}")
