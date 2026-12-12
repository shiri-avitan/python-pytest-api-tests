"""Create -> read -> update -> delete. Restful-Booker really saves the data,
so after each change the tests read the booking again to prove it was stored."""
import pytest

from api.data import build_booking
from api.models import Booking, CreatedBooking


@pytest.mark.smoke
@pytest.mark.crud
def test_create_booking(auth_api, booking_payload, cleanup):
    response = auth_api.create_booking(booking_payload)

    assert response.status_code == 200
    created = CreatedBooking.model_validate(response.json())  # schema check
    cleanup.append(created.bookingid)
    assert created.bookingid > 0
    assert created.booking.model_dump(mode="json") == booking_payload


@pytest.mark.crud
def test_get_booking_returns_saved_data(api, created_booking):
    booking_id, payload = created_booking

    response = api.get_booking(booking_id)

    assert response.status_code == 200
    booking = Booking.model_validate(response.json())
    assert booking.model_dump(mode="json") == payload


@pytest.mark.crud
def test_update_booking_replaces_all_fields(auth_api, created_booking):
    booking_id, payload = created_booking
    new_data = build_booking(firstname="Updated", totalprice=300, depositpaid=False,
                             additionalneeds="Late checkout")

    response = auth_api.update_booking(booking_id, new_data)

    assert response.status_code == 200
    assert response.json() == new_data
    # Read it again: the change must be stored, not only echoed
    assert auth_api.get_booking(booking_id).json() == new_data


@pytest.mark.crud
def test_partial_update_changes_only_the_sent_field(auth_api, created_booking):
    booking_id, payload = created_booking

    response = auth_api.partial_update_booking(booking_id, {"totalprice": 999})

    assert response.status_code == 200
    expected = {**payload, "totalprice": 999}
    assert response.json() == expected
    assert auth_api.get_booking(booking_id).json() == expected


@pytest.mark.crud
def test_delete_booking(auth_api, created_booking):
    booking_id, _ = created_booking

    response = auth_api.delete_booking(booking_id)

    assert response.ok  # the status code itself is a known bug: see test_known_bugs.py
    assert auth_api.get_booking(booking_id).status_code == 404


@pytest.mark.crud
@pytest.mark.auth
@pytest.mark.parametrize("action", ["update", "partial update", "delete"])
def test_changes_without_token_are_forbidden(api, auth_api, created_booking, action):
    booking_id, payload = created_booking

    if action == "update":
        response = api.update_booking(booking_id, build_booking())
    elif action == "partial update":
        response = api.partial_update_booking(booking_id, {"totalprice": 1})
    else:
        response = api.delete_booking(booking_id)

    assert response.status_code == 403
    # Nothing changed
    assert auth_api.get_booking(booking_id).json() == payload
