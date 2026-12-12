"""API client for Restful-Booker.

Tests never build URLs or headers themselves. They call these methods, so if the
API changes (a path, a header, how auth works), the fix is in one place.
This is the API version of the Page Object Model.
"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class BookingClient:
    def __init__(self, base_url: str, token: str | None = None, timeout: int = 15):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout

        # One session keeps the connection open and shares headers between requests
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        # The demo API runs on Heroku and can be slow to wake up: retry GETs on 502/503/504
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[502, 503, 504])
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    # ---------- helpers ----------
    def _url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def _auth_headers(self) -> dict:
        # Restful-Booker expects the token as a cookie on update and delete requests
        return {"Cookie": f"token={self.token}"} if self.token else {}

    # ---------- health ----------
    def ping(self) -> requests.Response:
        return self.session.get(self._url("ping"), timeout=self.timeout)

    # ---------- auth ----------
    def create_token(self, username: str, password: str) -> requests.Response:
        body = {"username": username, "password": password}
        return self.session.post(self._url("auth"), json=body, timeout=self.timeout)

    # ---------- bookings ----------
    def get_booking_ids(self, **filters) -> requests.Response:
        """Filters: firstname, lastname, checkin, checkout (sent as query parameters)."""
        return self.session.get(self._url("booking"), params=filters, timeout=self.timeout)

    def get_booking(self, booking_id) -> requests.Response:
        return self.session.get(self._url(f"booking/{booking_id}"), timeout=self.timeout)

    def create_booking(self, payload: dict) -> requests.Response:
        return self.session.post(self._url("booking"), json=payload, timeout=self.timeout)

    def update_booking(self, booking_id, payload: dict) -> requests.Response:
        return self.session.put(self._url(f"booking/{booking_id}"), json=payload,
                                headers=self._auth_headers(), timeout=self.timeout)

    def partial_update_booking(self, booking_id, payload: dict) -> requests.Response:
        return self.session.patch(self._url(f"booking/{booking_id}"), json=payload,
                                  headers=self._auth_headers(), timeout=self.timeout)

    def delete_booking(self, booking_id) -> requests.Response:
        return self.session.delete(self._url(f"booking/{booking_id}"),
                                   headers=self._auth_headers(), timeout=self.timeout)
