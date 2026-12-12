"""Test data builder.

build_booking() returns a valid booking. Each call gets a unique last name, so tests
never collide with each other or with other people using the same public API.
Pass keyword arguments to change only what a test cares about, for example:
    build_booking(totalprice=0)
"""
import uuid
from datetime import date, timedelta


def build_booking(**overrides) -> dict:
    checkin = date.today() + timedelta(days=30)
    booking = {
        "firstname": "Shiri",
        "lastname": f"QA-{uuid.uuid4().hex[:8]}",
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": (checkin + timedelta(days=4)).isoformat(),
        },
        "additionalneeds": "Breakfast",
    }
    booking.update(overrides)
    return booking
