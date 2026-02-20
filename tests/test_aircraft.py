import pytest

from aircraft import Aircraft


class TestAircraft:
    """Тесты для класса Aircraft."""

    def test_init_valid(self) -> None:
        a = Aircraft("UAL1621", "United States", 268.79, 10203.18)
        assert a.callsign == "UAL1621"
        assert a.origin_country == "United States"
        assert a.velocity == 268.79
        assert a.altitude == 10203.18

    def test_init_with_none(self) -> None:
        a = Aircraft("UAL1621", "United States", None, None)
        assert a.velocity is None
        assert a.altitude is None

    def test_validation_callsign(self) -> None:
        with pytest.raises(TypeError):
            Aircraft(123, "US", 100, 1000)  # type: ignore[arg-type]

    def test_validation_country(self) -> None:
        with pytest.raises(TypeError):
            Aircraft("UAL", 123, 100, 1000)  # type: ignore[arg-type]

    def test_validation_velocity_negative(self) -> None:
        with pytest.raises(ValueError):
            Aircraft("UAL", "US", -10, 1000)

    def test_validation_velocity_type(self) -> None:
        with pytest.raises(TypeError):
            Aircraft("UAL", "US", "fast", 1000)  # type: ignore[arg-type]

    def test_comparison_lt(self) -> None:
        a1 = Aircraft("A", "US", 100, 1000)
        a2 = Aircraft("B", "US", 200, 2000)
        a3 = Aircraft("C", "US", 150, None)
        assert a1 < a2
        assert not (a2 < a1)
        assert a3 < a1  # None считается меньше числа
        # a1 < a3 должно быть False, проверять не обязательно

    def test_comparison_gt(self) -> None:
        a1 = Aircraft("A", "US", 100, 1000)
        a2 = Aircraft("B", "US", 200, 2000)
        a3 = Aircraft("C", "US", 150, None)
        assert a2 > a1
        assert not (a1 > a2)
        assert a1 > a3  # число > None -> True
        assert not (a3 > a1)

    def test_equality(self) -> None:
        a1 = Aircraft("UAL", "US", 100, 1000)
        a2 = Aircraft("UAL", "US", 100, 1000)
        a3 = Aircraft("UAL", "US", 100, 2000)
        assert a1 == a2
        assert a1 != a3

    def test_faster_than(self) -> None:
        a1 = Aircraft("A", "US", 200, 1000)
        a2 = Aircraft("B", "US", 100, 2000)
        a3 = Aircraft("C", "US", None, 1500)
        assert a1.faster_than(a2)
        assert not a2.faster_than(a1)
        assert a1.faster_than(a3)  # 200 > None -> True
        assert not a3.faster_than(a1)  # None > 200? False

    def test_slower_than(self) -> None:
        a1 = Aircraft("A", "US", 200, 1000)
        a2 = Aircraft("B", "US", 100, 2000)
        a3 = Aircraft("C", "US", None, 1500)
        assert a2.slower_than(a1)
        assert not a1.slower_than(a2)
        assert a3.slower_than(a1)  # None < 200 -> True
        assert not a1.slower_than(a3)

    def test_to_dict_from_dict(self) -> None:
        a = Aircraft("UAL", "US", 123.45, 678.90)
        d = a.to_dict()
        assert d == {
            "callsign": "UAL",
            "origin_country": "US",
            "velocity": 123.45,
            "altitude": 678.90,
        }
        a2 = Aircraft.from_dict(d)
        assert a == a2
