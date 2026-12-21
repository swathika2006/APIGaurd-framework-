import json
from pathlib import Path
import allure
import pytest

DATA_FILE = Path(__file__).parent.parent / "data" / "booking_data.json"
BOOKING_DATA = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@allure.feature("Get Booking")
@pytest.mark.smoke
def test_get_booking_ids(client, validate_schema):
    """GET /booking returns 200 and a list of bookingid objects."""
    response = client.get_booking_ids()

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "booking_ids_schema.json")
    assert len(body) > 0


@allure.feature("Get Booking")
@pytest.mark.smoke
def test_get_booking_by_id(client, created_booking, validate_schema):
    """GET /booking/{id} returns the matching booking and passes schema validation."""
    booking_id, expected_payload = created_booking

    response = client.get_booking(booking_id)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "booking_schema.json")
    assert body == expected_payload


@allure.feature("Get Booking")
@pytest.mark.negative
@pytest.mark.regression
@pytest.mark.parametrize("booking_id", BOOKING_DATA["nonexistent_ids"])
def test_get_nonexistent_booking(client, booking_id):
    """Requesting a nonexistent booking ID returns 404 Not Found."""
    response = client.get_booking(booking_id)
    assert response.status_code == 404
