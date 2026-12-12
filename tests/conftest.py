"""Shared fixtures. pytest finds this file automatically.

A fixture is setup code that a test asks for by name, as a function argument.
- scope="session": created once for the whole run (the token, the clients)
- default scope:    created again for every test (fresh test data)
- code after `yield` runs after the test, even if the test failed: that's the cleanup
"""
import os

import pytest

from api.client import BookingClient
from api.data import build_booking

BASE_URL = os.getenv("BASE_URL", "https://restful-booker.herokuapp.com")
# Public demo credentials from the Restful-Booker docs. Override with environment variables.
USERNAME = os.getenv("API_USERNAME", "admin")
PASSWORD = os.getenv("API_PASSWORD", "password123")


@pytest.fixture(scope="session")
def api() -> BookingClient:
    """A client with no token: for public endpoints and for 'not allowed' tests."""
    return BookingClient(BASE_URL)


@pytest.fixture(scope="session")
def token(api) -> str:
    response = api.create_token(USERNAME, PASSWORD)
    assert response.status_code == 200, response.text
    return response.json()["token"]


@pytest.fixture(scope="session")
def auth_api(token) -> BookingClient:
    """A client that sends the auth token on update and delete."""
    return BookingClient(BASE_URL, token=token)


@pytest.fixture
def booking_payload() -> dict:
    return build_booking()


@pytest.fixture
def created_booking(auth_api, booking_payload):
    """Creates a booking before the test and deletes it after the test."""
    response = auth_api.create_booking(booking_payload)
    assert response.status_code == 200, response.text
    booking_id = response.json()["bookingid"]

    yield booking_id, booking_payload

    auth_api.delete_booking(booking_id)  # cleanup (harmless if the test already deleted it)


@pytest.fixture
def cleanup(auth_api):
    """For tests that create bookings themselves: append the ID and it's deleted after the test."""
    booking_ids = []
    yield booking_ids
    for booking_id in booking_ids:
        auth_api.delete_booking(booking_id)
