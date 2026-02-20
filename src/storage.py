"""
Модуль для работы с хранилищами данных о самолетах.
Содержит абстрактный базовый класс и реализацию для JSON-файлов.
"""

import csv
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List, cast

from aircraft import Aircraft


class BaseStorage(ABC):
    """Абстрактный базовый класс для хранилища данных о самолетах."""

    @abstractmethod
    def add_aircraft(self, aircraft: Aircraft) -> None:
        """Добавляет информацию о самолете в хранилище."""
        pass

    @abstractmethod
    def get_aircraft(self, **criteria: Any) -> List[Aircraft]:
        """
        Возвращает список самолетов, соответствующих критериям.
        Критерии передаются как именованные аргументы.
        """
        pass

    @abstractmethod
    def delete_aircraft(self, aircraft: Aircraft) -> None:
        """Удаляет информацию о самолете из хранилища."""
        pass


class JSONSaver(BaseStorage):
    """
    Хранилище данных о самолетах в JSON-файле.
    Файл не перезаписывается при каждом добавлении, а дополняется.
    Дубликаты (полностью совпадающие словари) не сохраняются.
    """

    def __init__(self, filename: str = "aircraft.json"):
        """
        Инициализация с указанием имени файла.
        Имя JSON-файла для хранения (по умолчанию aircraft.json)
        """
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        """Создает файл с пустым списком, если он не существует."""
        if not os.path.exists(self._filename):
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _load_data(self) -> List[Dict[str, Any]]:
        """Загружает данные из JSON-файла."""
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                return cast(List[Dict[str, Any]], json.load(f))
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_data(self, data: List[Dict[str, Any]]) -> None:
        """Сохраняет данные в JSON-файл."""
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def add_aircraft(self, aircraft: Aircraft) -> None:
        """
        Добавляет самолет в хранилище, если такого еще нет.
        Сравнение происходит по всем полям (словарь должен полностью совпадать).
        """
        data = self._load_data()
        new_entry = aircraft.to_dict()
        # Проверяем на дубликат
        if new_entry not in data:
            data.append(new_entry)
            self._save_data(data)

    def get_aircraft(self, **criteria: Any) -> List[Aircraft]:
        """
        Возвращает список самолетов, удовлетворяющих критериям.
        Критерии могут включать: callsign, origin_country, min_altitude, max_altitude и т.д.
        Если критерии не заданы, возвращает все самолеты.
        """
        data = self._load_data()
        result = []
        for item in data:
            match = True
            for key, value in criteria.items():
                if key == "min_altitude":
                    if item.get("altitude") is None or item["altitude"] < value:
                        match = False
                        break
                elif key == "max_altitude":
                    if item.get("altitude") is None or item["altitude"] > value:
                        match = False
                        break
                elif key == "min_velocity":
                    if item.get("velocity") is None or item["velocity"] < value:
                        match = False
                        break
                elif key == "max_velocity":
                    if item.get("velocity") is None or item["velocity"] > value:
                        match = False
                        break
                else:
                    # Прямое сравнение (callsign, origin_country)
                    if item.get(key) != value:
                        match = False
                        break
            if match:
                result.append(Aircraft.from_dict(item))
        return result

    def delete_aircraft(self, aircraft: Aircraft) -> None:
        """
        Удаляет самолет из хранилища.
        Удаляется первое вхождение с полностью совпадающими полями.
        """
        data = self._load_data()
        target = aircraft.to_dict()
        # Удаляем первое совпадение
        for i, item in enumerate(data):
            if item == target:
                del data[i]
                self._save_data(data)
                return
        print("Самолет не найден в хранилище, удаление не выполнено.")


# Дополнительный класс для работы с CSV-файлами (по желанию)


class CSVSaver(BaseStorage):
    """Хранилище данных о самолетах в CSV-файле."""

    def __init__(self, filename: str = "aircraft.csv"):
        self._filename = filename
        self._ensure_file_exists()

    def _ensure_file_exists(self) -> None:
        if not os.path.exists(self._filename):
            with open(self._filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["callsign", "origin_country", "velocity", "altitude"])

    def _load_data(self) -> List[Dict[str, Any]]:
        data = []
        try:
            with open(self._filename, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Преобразуем строки в нужные типы
                    row["velocity"] = (
                        float(row["velocity"]) if row["velocity"] else None
                    )
                    row["altitude"] = (
                        float(row["altitude"]) if row["altitude"] else None
                    )
                    data.append(row)
        except FileNotFoundError:
            pass
        return data

    def _save_data(self, data: List[Dict[str, Any]]) -> None:
        with open(self._filename, "w", newline="", encoding="utf-8") as f:
            fieldnames = ["callsign", "origin_country", "velocity", "altitude"]
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for row in data:
                # Преобразуем None в пустую строку для CSV
                row_copy = {k: ("" if v is None else v) for k, v in row.items()}
                writer.writerow(row_copy)

    def add_aircraft(self, aircraft: Aircraft) -> None:
        data = self._load_data()
        new_entry = aircraft.to_dict()
        if new_entry not in data:
            data.append(new_entry)
            self._save_data(data)

    def get_aircraft(self, **criteria: Any) -> List[Aircraft]:
        data = self._load_data()
        result = []
        for item in data:
            match = True
            for key, value in criteria.items():
                if key == "min_altitude":
                    if item.get("altitude") is None or item["altitude"] < value:
                        match = False
                        break
                elif key == "max_altitude":
                    if item.get("altitude") is None or item["altitude"] > value:
                        match = False
                        break
                elif key == "min_velocity":
                    if item.get("velocity") is None or item["velocity"] < value:
                        match = False
                        break
                elif key == "max_velocity":
                    if item.get("velocity") is None or item["velocity"] > value:
                        match = False
                        break
                else:
                    if item.get(key) != value:
                        match = False
                        break
            if match:
                result.append(Aircraft.from_dict(item))
        return result

    def delete_aircraft(self, aircraft: Aircraft) -> None:
        data = self._load_data()
        target = aircraft.to_dict()
        for i, item in enumerate(data):
            if item == target:
                del data[i]
                self._save_data(data)
                return
        print("Самолет не найден в хранилище, удаление не выполнено.")
