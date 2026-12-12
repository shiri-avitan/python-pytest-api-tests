"""Valid edge cases that the API must accept and store exactly as sent."""
import pytest

from api.data import build_booking
from api.models import CreatedBooking

EDGE_CASES = [
    pytest.param({"totalprice": 0}, id="zero price"),
    pytest.param({"depositpaid": False}, id="no deposit"),
    pytest.param({"firstname": "שירי"}, id="hebrew name"),
    pytest.param({"firstname": "Anne-Marie", "lastname": "O'Brien"}, id="hyphen and apostrophe"),
    pytest.param({"firstname": "A" * 100}, id="100-character name"),
    pytest.param({"additionalneeds": ""}, id="empty additional needs"),
]


@pytest.mark.validation
@pytest.mark.parametrize("overrides", EDGE_CASES)
def test_valid_edge_cases_are_saved_as_sent(auth_api, cleanup, overrides):
    payload = build_booking(**overrides)

    response = auth_api.create_booking(payload)

    assert response.status_code == 200, response.text
    created = CreatedBooking.model_validate(response.json())
    cleanup.append(created.bookingid)
    assert auth_api.get_booking(created.bookingid).json() == payload


@pytest.mark.validation
def test_additional_needs_is_optional(auth_api, cleanup):
    payload = build_booking()
    del payload["additionalneeds"]

    response = auth_api.create_booking(payload)

    assert response.status_code == 200, response.text
    cleanup.append(response.json()["bookingid"])
