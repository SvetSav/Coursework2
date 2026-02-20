import json
import os
import tempfile
from collections.abc import Iterator

import pytest

from aircraft import Aircraft
from storage import CSVSaver, JSONSaver


class TestJSONSaver:
    """Тесты для JSONSaver."""

    @pytest.fixture
    def temp_json(self) -> Iterator[str]:
        """Создает временный JSON-файл и возвращает его имя."""
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        yield path
        os.unlink(path)

    def test_add_aircraft(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a = Aircraft("CALL", "Country", 100.0, 1000.0)
        storage.add_aircraft(a)

        with open(temp_json, "r") as f:
            data = json.load(f)
        assert len(data) == 1
        assert data[0] == a.to_dict()

    def test_add_duplicate(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a = Aircraft("CALL", "Country", 100.0, 1000.0)
        storage.add_aircraft(a)
        storage.add_aircraft(a)  # второй раз

        with open(temp_json, "r") as f:
            data = json.load(f)
        assert len(data) == 1  # дубликат не добавлен

    def test_get_all_aircraft(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a1 = Aircraft("C1", "Ctry1", 100, 1000)
        a2 = Aircraft("C2", "Ctry2", 200, 2000)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)

        all_aircraft = storage.get_aircraft()
        assert len(all_aircraft) == 2
        assert a1 in all_aircraft
        assert a2 in all_aircraft

    def test_get_by_callsign(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a1 = Aircraft("C1", "Ctry1", 100, 1000)
        a2 = Aircraft("C2", "Ctry2", 200, 2000)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)

        result = storage.get_aircraft(callsign="C1")
        assert len(result) == 1
        assert result[0] == a1

    def test_get_by_origin_country(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a1 = Aircraft("C1", "USA", 100, 1000)
        a2 = Aircraft("C2", "Russia", 200, 2000)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)

        result = storage.get_aircraft(origin_country="USA")
        assert len(result) == 1
        assert result[0] == a1

    def test_get_by_altitude_range(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a1 = Aircraft("C1", "Ctry", 100, 500)
        a2 = Aircraft("C2", "Ctry", 200, 1500)
        a3 = Aircraft("C3", "Ctry", 300, 2500)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)
        storage.add_aircraft(a3)

        result = storage.get_aircraft(min_altitude=1000, max_altitude=2000)
        assert len(result) == 1
        assert result[0] == a2

    def test_delete_aircraft(self, temp_json: str) -> None:
        storage = JSONSaver(temp_json)
        a1 = Aircraft("C1", "Ctry", 100, 1000)
        a2 = Aircraft("C2", "Ctry", 200, 2000)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)

        storage.delete_aircraft(a1)
        remaining = storage.get_aircraft()
        assert len(remaining) == 1
        assert remaining[0] == a2


class TestCSVSaver:
    """Тесты для CSVSaver (аналогично JSON, но с CSV)."""

    @pytest.fixture
    def temp_csv(self) -> Iterator[str]:
        fd, path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
        yield path
        os.unlink(path)

    def test_add_aircraft(self, temp_csv: str) -> None:
        storage = CSVSaver(temp_csv)
        a = Aircraft("CALL", "Country", 100.0, 1000.0)
        storage.add_aircraft(a)

        result = storage.get_aircraft()
        assert len(result) == 1
        assert result[0] == a

    def test_add_duplicate(self, temp_csv: str) -> None:
        storage = CSVSaver(temp_csv)
        a = Aircraft("CALL", "Country", 100.0, 1000.0)
        storage.add_aircraft(a)
        storage.add_aircraft(a)

        result = storage.get_aircraft()
        assert len(result) == 1

    def test_delete(self, temp_csv: str) -> None:
        storage = CSVSaver(temp_csv)
        a1 = Aircraft("C1", "Ctry", 100, 1000)
        a2 = Aircraft("C2", "Ctry", 200, 2000)
        storage.add_aircraft(a1)
        storage.add_aircraft(a2)

        storage.delete_aircraft(a1)
        result = storage.get_aircraft()
        assert len(result) == 1
        assert result[0] == a2
