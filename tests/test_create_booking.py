import json
from pathlib import Path
import allure
import pytest

DATA_FILE = Path(__file__).parent.parent / "data" / "booking_data.json"
BOOKING_DATA = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@allure.feature("Create Booking")
@pytest.mark.smoke
@pytest.mark.parametrize(
    "case",
    BOOKING_DATA["valid_bookings"],
    ids=[c["name"] for c in BOOKING_DATA["valid_bookings"]],
)
def test_create_booking_success(client, auth_client, validate_schema, case):
    """Creating a valid booking returns 200 and matches the created-booking schema."""
    response = client.create_booking(case["payload"])

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "booking_created_schema.json")
    assert body["booking"] == case["payload"]

    # Clean up the booking created in this test
    auth_client.delete_booking(body["bookingid"])


@allure.feature("Create Booking")
@pytest.mark.negative
@pytest.mark.regression
# Possible API bug: POST /booking returns 500 Internal Server Error instead of 400 for missing fields.
@pytest.mark.xfail(
    reason="API bug: missing required fields return HTTP 500 instead of 400 Bad Request."
)
@pytest.mark.parametrize(
    "case",
    BOOKING_DATA["missing_field_bookings"],
    ids=[c["name"] for c in BOOKING_DATA["missing_field_bookings"]],
)
def test_create_booking_missing_fields(client, case):
    """Missing required fields should return HTTP 400 Bad Request."""
    response = client.create_booking(case["payload"])
    assert response.status_code == 400, (
        f"Expected 400 for {case['name']}, got {response.status_code}: {response.text}"
    )


@allure.feature("Create Booking")
@pytest.mark.negative
@pytest.mark.regression
# Possible API bug: wrong data types return 500 or get coerced to 200 instead of returning 400.
@pytest.mark.xfail(
    reason="API bug: wrong data types return HTTP 500 or 200 instead of 400 Bad Request."
)
@pytest.mark.parametrize(
    "case",
    BOOKING_DATA["wrong_type_bookings"],
    ids=[c["name"] for c in BOOKING_DATA["wrong_type_bookings"]],
)
def test_create_booking_wrong_data_types(client, auth_client, case):
    """Invalid field data types should be rejected with HTTP 400."""
    response = client.create_booking(case["payload"])

    # Clean up if the API unexpectedly created a booking
    if response.status_code == 200 and "bookingid" in response.json():
        auth_client.delete_booking(response.json()["bookingid"])

    assert response.status_code == 400, (
        f"Expected 400 for {case['name']}, got {response.status_code}: {response.text}"
    )


@allure.feature("Create Booking")
@pytest.mark.regression
# Possible API bug: Restful-Booker performs little input validation on strings, prices, and dates.
@pytest.mark.parametrize(
    "case",
    [
        pytest.param(c, marks=pytest.mark.xfail(reason=c["reason"]), id=c["name"])
        for c in BOOKING_DATA["boundary_bookings"]
    ],
)
def test_create_booking_boundary_values(client, auth_client, case):
    """Boundary and invalid domain values should be rejected with HTTP 400."""
    response = client.create_booking(case["payload"])

    # Clean up if the API unexpectedly accepted the invalid payload
    if response.status_code == 200 and "bookingid" in response.json():
        auth_client.delete_booking(response.json()["bookingid"])

    assert response.status_code == 400, (
        f"Expected 400 for {case['name']}, got {response.status_code}: {response.text}"
    )
