import logging
import requests

from config.settings import Settings

# Basic logger so every request and response is visible in test logs
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("APIGuard")


class RestfulBookerClient:
    """Reusable HTTP client for the Restful-Booker API."""

    def __init__(
        self,
        base_url: str | None = None,
        timeout: int | None = None,
        token: str | None = None,
    ):
        self.base_url = (base_url or Settings.BASE_URL).rstrip("/")
        self.timeout = timeout if timeout is not None else Settings.TIMEOUT
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )
        if token:
            self.set_token(token)

    def set_token(self, token: str | None):
        """Attach or remove the auth token cookie."""
        if token:
            self.session.headers["Cookie"] = f"token={token}"
        else:
            self.session.headers.pop("Cookie", None)

    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Send an HTTP request with logging and a default timeout."""
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)

        # Allow per-call header override or removing auth without changing the session
        headers = dict(self.session.headers)
        if kwargs.pop("omit_auth", False):
            headers.pop("Cookie", None)
        extra_headers = kwargs.pop("headers", None)
        if extra_headers:
            headers.update(extra_headers)

        logger.info("%s %s", method.upper(), url)
        if "json" in kwargs:
            logger.debug("Request body: %s", kwargs["json"])

        response = self.session.request(method, url, headers=headers, **kwargs)
        logger.info("Response status: %s", response.status_code)
        logger.debug("Response body: %s", response.text)
        return response

    def create_token(self, username: str, password: str) -> requests.Response:
        """POST /auth to request an authentication token."""
        payload = {"username": username, "password": password}
        return self._request("POST", "/auth", json=payload)

    def get_booking_ids(self, params: dict | None = None) -> requests.Response:
        """GET /booking to list booking IDs."""
        return self._request("GET", "/booking", params=params)

    def get_booking(self, booking_id) -> requests.Response:
        """GET /booking/{id} to fetch a single booking."""
        return self._request("GET", f"/booking/{booking_id}")

    def create_booking(self, payload: dict) -> requests.Response:
        """POST /booking to create a new booking."""
        return self._request("POST", "/booking", json=payload)

    def update_booking(
        self, booking_id, payload: dict, token: str | None = None, use_default_auth: bool = True
    ) -> requests.Response:
        """PUT /booking/{id} to replace an existing booking."""
        headers = {"Cookie": f"token={token}"} if token is not None else None
        omit_auth = token is None and not use_default_auth
        return self._request(
            "PUT", f"/booking/{booking_id}", json=payload, headers=headers, omit_auth=omit_auth
        )

    def delete_booking(
        self, booking_id, token: str | None = None, use_default_auth: bool = True
    ) -> requests.Response:
        """DELETE /booking/{id} to remove a booking."""
        headers = {"Cookie": f"token={token}"} if token is not None else None
        omit_auth = token is None and not use_default_auth
        return self._request(
            "DELETE", f"/booking/{booking_id}", headers=headers, omit_auth=omit_auth
        )
