import json
from pathlib import Path
import pytest
from jsonschema import validate

from clients.api_client import RestfulBookerClient
from config.settings import Settings

ROOT_DIR = Path(__file__).parent
SCHEMAS_DIR = ROOT_DIR / "schemas"
DATA_DIR = ROOT_DIR / "data"


@pytest.fixture(scope="session")
def client() -> RestfulBookerClient:
    """Return a shared API client without an auth token."""
    return RestfulBookerClient()


@pytest.fixture(scope="session")
def auth_token(client: RestfulBookerClient) -> str:
    """Log in once per test session and return the auth token."""
    response = client.create_token(Settings.USERNAME, Settings.PASSWORD)
    assert response.status_code == 200, f"Login failed: {response.text}"
    token = response.json().get("token")
    assert token, f"No token returned in login response: {response.text}"
    return token


@pytest.fixture(scope="session")
def auth_client(auth_token: str) -> RestfulBookerClient:
    """Return a shared API client with a valid auth token attached."""
    return RestfulBookerClient(token=auth_token)


@pytest.fixture
def created_booking(auth_client: RestfulBookerClient):
    """Create a booking for a test and delete it afterward."""
    data = json.loads((DATA_DIR / "booking_data.json").read_text(encoding="utf-8"))
    payload = data["valid_bookings"][0]["payload"]

    response = auth_client.create_booking(payload)
    assert response.status_code == 200, f"Setup booking failed: {response.text}"
    booking_id = response.json()["bookingid"]

    yield booking_id, payload

    # Best-effort cleanup (the test itself may already have deleted it)
    auth_client.delete_booking(booking_id)


@pytest.fixture(scope="session")
def validate_schema():
    """Validate response JSON against a schema file in schemas/."""
    def _validate(data, schema_name: str):
        schema_path = SCHEMAS_DIR / schema_name
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        validate(instance=data, schema=schema)

    return _validate
