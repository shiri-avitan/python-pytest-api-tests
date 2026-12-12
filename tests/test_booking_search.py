import pytest

from api.models import BookingId


@pytest.mark.search
def test_list_returns_booking_ids(api):
    response = api.get_booking_ids()

    assert response.status_code == 200
    ids = [BookingId.model_validate(item).bookingid for item in response.json()]
    assert len(ids) > 0
    assert len(ids) == len(set(ids)), "booking IDs must be unique"


@pytest.mark.search
def test_filter_by_name_finds_the_booking(api, created_booking):
    booking_id, payload = created_booking

    response = api.get_booking_ids(firstname=payload["firstname"], lastname=payload["lastname"])

    assert response.status_code == 200
    assert {"bookingid": booking_id} in response.json()


@pytest.mark.search
def test_filter_with_no_match_returns_empty_list(api):
    response = api.get_booking_ids(firstname="Nobody", lastname="does-not-exist-123")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.search
@pytest.mark.parametrize("booking_id", [999999999, 0, "abc"], ids=["huge id", "zero", "text"])
def test_missing_booking_returns_404(api, booking_id):
    response = api.get_booking(booking_id)

    assert response.status_code == 404
