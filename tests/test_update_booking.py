import json
from pathlib import Path
import allure
import pytest

BOOKING_DATA = json.loads(
    (Path(__file__).parent.parent / "data" / "booking_data.json").read_text(encoding="utf-8")
)
AUTH_DATA = json.loads(
    (Path(__file__).parent.parent / "data" / "auth_data.json").read_text(encoding="utf-8")
)


@allure.feature("Update Booking")
@pytest.mark.smoke
def test_update_booking_success(auth_client, created_booking, validate_schema):
    """Authorized PUT /booking/{id} updates the booking and matches the schema."""
    booking_id, _ = created_booking
    updated_payload = BOOKING_DATA["updated_booking"]

    response = auth_client.update_booking(booking_id, updated_payload)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "booking_schema.json")
    assert body == updated_payload


@allure.feature("Update Booking")
@pytest.mark.negative
@pytest.mark.regression
def test_update_booking_without_token(client, created_booking):
    """Updating a booking without an auth token returns 403 Forbidden."""
    booking_id, _ = created_booking

    response = client.update_booking(
        booking_id, BOOKING_DATA["updated_booking"], use_default_auth=False
    )
    assert response.status_code == 403


@allure.feature("Update Booking")
@pytest.mark.negative
@pytest.mark.regression
@pytest.mark.parametrize("bad_token", AUTH_DATA["invalid_tokens"])
def test_update_booking_with_wrong_token(client, created_booking, bad_token):
    """Updating a booking with an invalid token returns 403 Forbidden."""
    booking_id, _ = created_booking

    response = client.update_booking(
        booking_id, BOOKING_DATA["updated_booking"], token=bad_token
    )
    assert response.status_code == 403


@allure.feature("Update Booking")
@pytest.mark.negative
@pytest.mark.regression
# Possible API bug: PUT /booking/{nonexistent} returns 405 Method Not Allowed instead of 404.
@pytest.mark.xfail(
    reason="API bug: updating a nonexistent booking returns HTTP 405 instead of 404 Not Found."
)
@pytest.mark.parametrize("booking_id", BOOKING_DATA["nonexistent_ids"])
def test_update_nonexistent_booking(auth_client, booking_id):
    """Updating a nonexistent booking ID should return 404 Not Found."""
    response = auth_client.update_booking(booking_id, BOOKING_DATA["updated_booking"])
    assert response.status_code == 404, (
        f"Expected 404 for id={booking_id}, got {response.status_code}: {response.text}"
    )
