"""
Модуль для работы с информацией о самолетах.
Определяет класс Aircraft, представляющий отдельное воздушное судно.
"""

from typing import Any, Optional


class Aircraft:
    """
    Класс, представляющий самолет с основными характеристиками.
    Использует __slots__ для экономии памяти.
    Поддерживает сравнение по скорости и высоте.
    """

    __slots__ = ("_callsign", "_origin_country", "_velocity", "_altitude")

    def __init__(
        self,
        callsign: str,
        origin_country: str,
        velocity: Optional[float],
        altitude: Optional[float],
    ):
        """
        Инициализация экземпляра самолета.

        :param callsign: позывной (строка)
        :param origin_country: страна регистрации (строка)
        :param velocity: скорость в м/с (float или None)
        :param altitude: высота в метрах (float или None)
        """
        self._callsign = self._validate_callsign(callsign)
        self._origin_country = self._validate_country(origin_country)
        self._velocity = self._validate_velocity(velocity)
        self._altitude = self._validate_altitude(altitude)

    # --- Валидаторы (приватные) ---
    @staticmethod
    def _validate_callsign(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Позывной должен быть строкой")
        return value.strip() or "N/A"

    @staticmethod
    def _validate_country(value: str) -> str:
        if not isinstance(value, str):
            raise TypeError("Страна регистрации должна быть строкой")
        return value.strip() or "Unknown"

    @staticmethod
    def _validate_velocity(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        if not isinstance(value, (int, float)):
            raise TypeError("Скорость должна быть числом")
        if value < 0:
            raise ValueError("Скорость не может быть отрицательной")
        return float(value)

    @staticmethod
    def _validate_altitude(value: Optional[float]) -> Optional[float]:
        if value is None:
            return None
        if not isinstance(value, (int, float)):
            raise TypeError("Высота должна быть числом")
        # Высота может быть отрицательной (ниже уровня моря), но обычно нет
        # Оставим без ограничения
        return float(value)

    # --- Геттеры (свойства) ---
    @property
    def callsign(self) -> str:
        return self._callsign

    @property
    def origin_country(self) -> str:
        return self._origin_country

    @property
    def velocity(self) -> Optional[float]:
        return self._velocity

    @property
    def altitude(self) -> Optional[float]:
        return self._altitude

    # --- Методы сравнения ---
    def __lt__(self, other: object) -> bool:
        """Сравнение по высоте (меньше)"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        # Если высота отсутствует, считаем ее меньше любой существующей
        # Для определенности: None считаем меньше любого числа.
        if self.altitude is None:
            return True
        if other.altitude is None:
            return False
        return self.altitude < other.altitude

    def __gt__(self, other: object) -> bool:
        """Сравнение по высоте (больше)"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        if self.altitude is None:
            return False
        if other.altitude is None:
            return True
        return self.altitude > other.altitude

    def __eq__(self, other: object) -> bool:
        """Сравнение на равенство (по позывному, стране, скорости и высоте)"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        return (
            self.callsign == other.callsign
            and self.origin_country == other.origin_country
            and self.velocity == other.velocity
            and self.altitude == other.altitude
        )

    def __repr__(self) -> str:
        return (
            f"Aircraft(callsign={self.callsign!r}, "
            f"origin_country={self.origin_country!r}, "
            f"velocity={self.velocity}, altitude={self.altitude})"
        )

    # --- Дополнительные методы для сравнения по скорости ---
    def faster_than(self, other: "Aircraft") -> bool:
        """Сравнение по скорости (True если текущий быстрее)"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        if self.velocity is None:
            return False
        if other.velocity is None:
            return True
        return self.velocity > other.velocity

    def slower_than(self, other: "Aircraft") -> bool:
        """Сравнение по скорости (True если текущий медленнее)"""
        if not isinstance(other, Aircraft):
            return NotImplemented
        if self.velocity is None:
            return True
        if other.velocity is None:
            return False
        return self.velocity < other.velocity

    # --- Преобразование из словаря (для создания из JSON) ---
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Aircraft":
        """Создает объект Aircraft из словаря (например, из JSON)"""
        return cls(
            callsign=data.get("callsign", ""),
            origin_country=data.get("origin_country", ""),
            velocity=data.get("velocity"),
            altitude=data.get("altitude"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Преобразует объект в словарь для сохранения в JSON"""
        return {
            "callsign": self.callsign,
            "origin_country": self.origin_country,
            "velocity": self.velocity,
            "altitude": self.altitude,
        }
