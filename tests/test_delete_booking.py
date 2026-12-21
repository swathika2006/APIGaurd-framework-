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


@allure.feature("Delete Booking")
@pytest.mark.smoke
def test_delete_booking_success(auth_client, created_booking):
    """Authorized DELETE removes the booking so a follow-up GET returns 404."""
    booking_id, _ = created_booking

    delete_response = auth_client.delete_booking(booking_id)
    # Note: Restful-Booker returns 201 Created for a successful DELETE
    assert delete_response.status_code == 201

    get_response = auth_client.get_booking(booking_id)
    assert get_response.status_code == 404


@allure.feature("Delete Booking")
@pytest.mark.negative
@pytest.mark.regression
def test_delete_booking_without_token(client, created_booking):
    """Deleting a booking without an auth token returns 403 Forbidden."""
    booking_id, _ = created_booking

    response = client.delete_booking(booking_id, use_default_auth=False)
    assert response.status_code == 403


@allure.feature("Delete Booking")
@pytest.mark.negative
@pytest.mark.regression
@pytest.mark.parametrize("bad_token", AUTH_DATA["invalid_tokens"])
def test_delete_booking_with_wrong_token(client, created_booking, bad_token):
    """Deleting a booking with an invalid token returns 403 Forbidden."""
    booking_id, _ = created_booking

    response = client.delete_booking(booking_id, token=bad_token)
    assert response.status_code == 403


@allure.feature("Delete Booking")
@pytest.mark.negative
@pytest.mark.regression
# Possible API bug: DELETE /booking/{nonexistent} returns 405 Method Not Allowed instead of 404.
@pytest.mark.xfail(
    reason="API bug: deleting a nonexistent booking returns HTTP 405 instead of 404 Not Found."
)
@pytest.mark.parametrize("booking_id", BOOKING_DATA["nonexistent_ids"])
def test_delete_nonexistent_booking(auth_client, booking_id):
    """Deleting a nonexistent booking ID should return 404 Not Found."""
    response = auth_client.delete_booking(booking_id)
    assert response.status_code == 404, (
        f"Expected 404 for id={booking_id}, got {response.status_code}: {response.text}"
    )
