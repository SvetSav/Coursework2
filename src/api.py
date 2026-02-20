"""
Модуль для взаимодействия с внешними API (Nominatim и OpenSky Network).
Содержит абстрактный базовый класс и конкретную реализацию.
"""

import time
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Tuple, cast

import requests


class BaseAircraftAPI(ABC):
    """
    Абстрактный базовый класс для API получения информации о самолетах по стране.
    Определяет интерфейс для подключения и получения данных.
    """

    @abstractmethod
    def _connect(
        self, url: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Приватный метод для отправки HTTP-запроса и получения JSON-ответа.
        Должен обрабатывать ошибки подключения и статус-коды.
        """
        pass

    @abstractmethod
    def get_aircraft_by_country(self, country_name: str) -> List[Dict[str, Any]]:
        """
        Получает список самолетов, находящихся в воздушном пространстве указанной страны.
        Возвращает список словарей с данными о самолетах в формате OpenSky.
        """
        pass


class AircraftAPI(BaseAircraftAPI):
    """
    Конкретная реализация API для получения данных о самолетах.
    Использует Nominatim для получения границ страны и OpenSky для получения самолетов в этой области.
    """

    # Базовые URL API
    NOMINATIM_URL: str = "https://nominatim.openstreetmap.org/search"
    OPENSKY_STATES_URL: str = "https://opensky-network.org/api/states/all"

    # Задержка между запросами к Nominatim (уважение политики использования)
    NOMINATIM_DELAY: int = 1  # секунда

    def __init__(self) -> None:
        self._last_nominatim_request: float = 0.0

    def _connect(
        self, url: str, params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Отправляет GET-запрос и возвращает JSON-ответ.
        В случае ошибки HTTP или отсутствия JSON возвращает пустой словарь.
        """
        headers = {
            "User-Agent": "AircraftDataCollector/1.0 (luca_aluca92@mail.ru)"  # Для пользователя: замените на свой email
        }
        try:
            response = requests.get(url, params=params, headers=headers, timeout=10)
            response.raise_for_status()
            return cast(Dict[str, Any], response.json())
        except requests.exceptions.HTTPError as e:
            print(f"HTTP ошибка {e.response.status_code} при подключении к {url}: {e}")
            return {}
        except (requests.RequestException, ValueError) as e:
            print(f"Ошибка подключения к {url}: {e}")
            return {}

    def _get_country_boundingbox(
        self, country_name: str
    ) -> Optional[Tuple[float, float, float, float]]:
        """
        Получает bounding box страны через Nominatim API.
        Возвращает кортеж (south, north, west, east) или None, если не найдено.
        """
        # Задержка для соблюдения ограничений Nominatim
        now = time.time()
        if now - self._last_nominatim_request < self.NOMINATIM_DELAY:
            time.sleep(self.NOMINATIM_DELAY - (now - self._last_nominatim_request))

        params = {"q": country_name, "format": "json", "limit": 1}
        data = self._connect(self.NOMINATIM_URL, params)
        self._last_nominatim_request = time.time()

        if not data or not isinstance(data, list) or len(data) == 0:
            print(f"Страна '{country_name}' не найдена в Nominatim.")
            return None

        # Извлекаем boundingbox из первого результата
        boundingbox = data[0].get("boundingbox")
        if boundingbox and len(boundingbox) == 4:
            # Nominatim возвращает [south, north, west, east] как строки
            try:
                south = float(boundingbox[0])
                north = float(boundingbox[1])
                west = float(boundingbox[2])
                east = float(boundingbox[3])
                return (south, north, west, east)
            except (ValueError, TypeError):
                print("Ошибка преобразования координат boundingbox.")
        return None

    def get_aircraft_by_country(self, country_name: str) -> List[Dict[str, Any]]:
        """
        Получает список самолетов в границах страны.
        """
        bbox = self._get_country_boundingbox(country_name)
        if bbox is None:
            return []

        south, north, west, east = bbox
        # Формируем параметры для OpenSky API
        params = {"lamin": south, "lomin": west, "lamax": north, "lomax": east}
        data = self._connect(self.OPENSKY_STATES_URL, params)
        if not data or "states" not in data or data["states"] is None:
            print("Не удалось получить данные о самолетах от OpenSky.")
            return []

        aircraft_list = []
        for state in data["states"]:
            if state is None:
                continue
            # Индексы согласно документации OpenSky
            callsign = state[1].strip() if state[1] else None
            origin_country = state[2] if state[2] else None
            velocity = state[9]
            altitude = state[13]

            # Пропускаем записи без позывного или страны (неинформативно)
            if not callsign or not origin_country:
                continue

            aircraft_list.append(
                {
                    "callsign": callsign,
                    "origin_country": origin_country,
                    "velocity": velocity,
                    "altitude": altitude,
                }
            )

        return aircraft_list
