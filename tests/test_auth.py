import json
from pathlib import Path
import allure
import pytest

from config.settings import Settings

DATA_FILE = Path(__file__).parent.parent / "data" / "auth_data.json"
AUTH_DATA = json.loads(DATA_FILE.read_text(encoding="utf-8"))


@allure.feature("Authentication")
@pytest.mark.smoke
def test_valid_login(client, validate_schema):
    """Valid credentials return 200 and a token matching auth schema."""
    response = client.create_token(Settings.USERNAME, Settings.PASSWORD)

    assert response.status_code == 200
    body = response.json()
    validate_schema(body, "auth_schema.json")
    assert body["token"]


@allure.feature("Authentication")
@pytest.mark.negative
@pytest.mark.regression
# Possible API bug: POST /auth returns 200 {"reason": "Bad credentials"} instead of 401 Unauthorized.
@pytest.mark.xfail(
    reason="API bug: Restful-Booker returns HTTP 200 with 'Bad credentials' instead of 401."
)
@pytest.mark.parametrize(
    "case",
    AUTH_DATA["invalid_credentials"],
    ids=[c["name"] for c in AUTH_DATA["invalid_credentials"]],
)
def test_invalid_login_returns_401(client, case):
    """Invalid login should return HTTP 401 Unauthorized."""
    response = client.create_token(case["username"], case["password"])
    assert response.status_code == 401, (
        f"Expected 401 for {case['name']}, got {response.status_code}: {response.text}"
    )


@allure.feature("Authentication")
@pytest.mark.negative
@pytest.mark.regression
@pytest.mark.parametrize(
    "case",
    AUTH_DATA["invalid_credentials"],
    ids=[c["name"] for c in AUTH_DATA["invalid_credentials"]],
)
def test_invalid_login_has_no_token(client, case):
    """Invalid login must not issue an authentication token."""
    response = client.create_token(case["username"], case["password"])
    body = response.json()

    assert "token" not in body
    assert body.get("reason") == "Bad credentials"
