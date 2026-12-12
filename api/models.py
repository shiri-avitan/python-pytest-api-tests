"""Response models (pydantic).

Calling Booking.model_validate(response.json()) checks the whole response in one line:
every required field is there, every field has the right type, dates are real dates,
and there are no unexpected extra fields. If anything is wrong, the test fails with a
clear message that names the field.
"""
from datetime import date

from pydantic import BaseModel, ConfigDict


class BookingDates(BaseModel):
    model_config = ConfigDict(extra="forbid")

    checkin: date
    checkout: date


class Booking(BaseModel):
    model_config = ConfigDict(extra="forbid")

    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str | None = None


class CreatedBooking(BaseModel):
    """The response of POST /booking: the new ID plus the saved booking."""
    model_config = ConfigDict(extra="forbid")

    bookingid: int
    booking: Booking


class BookingId(BaseModel):
    """One item in the list returned by GET /booking."""
    bookingid: int
