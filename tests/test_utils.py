from typing import Iterator, List

import pytest

from aircraft import Aircraft
from utils import (
    filter_by_altitude_range,
    filter_by_origin_country,
    get_top_n,
    sort_by_altitude,
)


@pytest.fixture
def sample_aircraft() -> Iterator[List[Aircraft]]:
    a1 = Aircraft("A1", "USA", 100, 500)
    a2 = Aircraft("A2", "Russia", 200, 1500)
    a3 = Aircraft("A3", "USA", 300, 2500)
    a4 = Aircraft("A4", "Canada", 400, None)
    yield [a1, a2, a3, a4]


def test_filter_by_origin_country(sample_aircraft: List[Aircraft]) -> None:
    result = filter_by_origin_country(sample_aircraft, ["USA"])
    assert len(result) == 2
    assert all(a.origin_country == "USA" for a in result)

    result = filter_by_origin_country(sample_aircraft, [])
    assert result == sample_aircraft

    result = filter_by_origin_country(sample_aircraft, ["usa"])  # регистронезависимость
    assert len(result) == 2


def test_filter_by_altitude_range(sample_aircraft: List[Aircraft]) -> None:
    result = filter_by_altitude_range(sample_aircraft, 1000, 2000)
    assert len(result) == 1
    assert result[0].callsign == "A2"

    result = filter_by_altitude_range(sample_aircraft, None, 2000)
    assert len(result) == 2  # A1 (500) и A2 (1500)
    assert {a.callsign for a in result} == {"A1", "A2"}

    result = filter_by_altitude_range(sample_aircraft, 1000, None)
    assert len(result) == 2  # A2 (1500) и A3 (2500)

    result = filter_by_altitude_range(sample_aircraft, 3000, 4000)
    assert result == []


def test_sort_by_altitude(sample_aircraft: List[Aircraft]) -> None:
    sorted_asc = sort_by_altitude(sample_aircraft)
    assert sorted_asc[0].callsign == "A4"  # None
    assert sorted_asc[1].callsign == "A1"
    assert sorted_asc[2].callsign == "A2"
    assert sorted_asc[3].callsign == "A3"

    sorted_desc = sort_by_altitude(sample_aircraft, reverse=True)
    assert sorted_desc[0].callsign == "A3"
    assert sorted_desc[1].callsign == "A2"
    assert sorted_desc[2].callsign == "A1"
    assert sorted_desc[3].callsign == "A4"


def test_get_top_n(sample_aircraft: List[Aircraft]) -> None:
    top = get_top_n(sample_aircraft, 2)
    assert len(top) == 2
    assert top == sample_aircraft[:2]

    top = get_top_n(sample_aircraft, 10)
    assert len(top) == 4
