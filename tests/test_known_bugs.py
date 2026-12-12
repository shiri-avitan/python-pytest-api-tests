"""Bugs found in Restful-Booker while writing this suite.

Each test asserts what the API SHOULD do, so today it fails. @pytest.mark.xfail marks
it as an expected failure: the run stays green and the report lists it as "xfailed".
Because xfail_strict = true (pytest.ini), if a bug is ever fixed the test passes,
the run fails, and we know to move the test into the main suite.
"""
import pytest

from api.data import build_booking
from tests.conftest import USERNAME


@pytest.mark.bug
@pytest.mark.xfail(reason="BUG-001: wrong credentials return 200 OK instead of 401")
def test_wrong_credentials_return_401(api):
    response = api.create_token(USERNAME, "wrong-password")

    assert response.status_code == 401


@pytest.mark.bug
@pytest.mark.xfail(reason="BUG-002: successful delete returns 201 Created instead of 200 or 204")
def test_delete_returns_200_or_204(auth_api, created_booking):
    booking_id, _ = created_booking

    response = auth_api.delete_booking(booking_id)

    assert response.status_code in (200, 204)


@pytest.mark.bug
@pytest.mark.xfail(reason="BUG-003: a booking with missing fields crashes the server (500) instead of 400")
def test_missing_required_fields_return_400(auth_api):
    response = auth_api.create_booking({"firstname": "OnlyName"})

    assert response.status_code == 400


@pytest.mark.bug
@pytest.mark.xfail(reason="BUG-004: a negative total price is accepted")
def test_negative_price_is_rejected(auth_api, cleanup):
    response = auth_api.create_booking(build_booking(totalprice=-50))
    if response.ok:
        cleanup.append(response.json()["bookingid"])

    assert response.status_code == 400


@pytest.mark.bug
@pytest.mark.xfail(reason="BUG-005: a checkout date before the checkin date is accepted")
def test_checkout_before_checkin_is_rejected(auth_api, cleanup):
    payload = build_booking(bookingdates={"checkin": "2027-01-10", "checkout": "2027-01-01"})

    response = auth_api.create_booking(payload)
    if response.ok:
        cleanup.append(response.json()["bookingid"])

    assert response.status_code == 400
