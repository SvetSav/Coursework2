from unittest.mock import MagicMock, patch

import requests

from api import AircraftAPI


class TestAircraftAPI:
    """Тесты для класса AircraftAPI."""

    @patch("api.requests.get")
    def test_connect_success(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.json.return_value = {"key": "value"}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        api = AircraftAPI()
        result = api._connect("http://test.com")
        assert result == {"key": "value"}

    @patch("api.requests.get")
    def test_connect_request_exception(self, mock_get: MagicMock) -> None:
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection error")
        api = AircraftAPI()
        result = api._connect("http://test.com")
        assert result == {}

    @patch("api.requests.get")
    def test_connect_json_decode_error(self, mock_get: MagicMock) -> None:
        mock_response = MagicMock()
        mock_response.json.side_effect = ValueError("Invalid JSON")
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        api = AircraftAPI()
        result = api._connect("http://test.com")
        assert result == {}

    @patch("api.AircraftAPI._connect")
    def test_get_country_boundingbox_found(self, mock_connect: MagicMock) -> None:
        mock_connect.return_value = [{"boundingbox": ["10.0", "20.0", "30.0", "40.0"]}]
        api = AircraftAPI()
        bbox = api._get_country_boundingbox("Testland")
        assert bbox == (10.0, 20.0, 30.0, 40.0)

    @patch("api.AircraftAPI._connect")
    def test_get_country_boundingbox_not_found(self, mock_connect: MagicMock) -> None:
        mock_connect.return_value = []
        api = AircraftAPI()
        bbox = api._get_country_boundingbox("Nowhere")
        assert bbox is None

    @patch("api.AircraftAPI._get_country_boundingbox")
    @patch("api.AircraftAPI._connect")
    def test_get_aircraft_by_country_success(
        self, mock_connect: MagicMock, mock_bbox: MagicMock
    ) -> None:
        mock_bbox.return_value = (10, 20, 30, 40)
        mock_connect.return_value = {
            "states": [
                [
                    "abc123",
                    "CALL1",
                    "Country1",
                    123,
                    456,
                    35.0,
                    15.0,
                    1000,
                    False,
                    250.0,
                    0,
                    0,
                    None,
                    3000,
                    None,
                    False,
                    0,
                ],
                [
                    "def456",
                    "CALL2",
                    "Country2",
                    124,
                    457,
                    36.0,
                    16.0,
                    2000,
                    False,
                    300.0,
                    0,
                    0,
                    None,
                    4000,
                    None,
                    False,
                    0,
                ],
            ]
        }
        api = AircraftAPI()
        result = api.get_aircraft_by_country("Testland")
        assert len(result) == 2
        assert result[0]["callsign"] == "CALL1"
        assert result[0]["origin_country"] == "Country1"
        assert result[0]["velocity"] == 250.0
        assert result[0]["altitude"] == 3000
        assert result[1]["callsign"] == "CALL2"

    @patch("api.AircraftAPI._get_country_boundingbox")
    def test_get_aircraft_by_country_no_bbox(self, mock_bbox: MagicMock) -> None:
        mock_bbox.return_value = None
        api = AircraftAPI()
        result = api.get_aircraft_by_country("Nowhere")
        assert result == []
