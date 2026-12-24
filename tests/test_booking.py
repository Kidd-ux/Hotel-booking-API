import pytest
from datetime import date, timedelta
from exceptions import TooManyGuestsError, InvalidBookingDatesError


async def test_get_users_bookings(client, guest_headers):
    res = await client.get("/bookings", headers=guest_headers)
    assert res.status_code == 200
    assert res.json() == []


async def test_create_booking(client, room, guest_headers):
    today = date.today()
    check_in = today + timedelta(days=5)
    check_out = today + timedelta(days=8)

    res = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert res.status_code == 201
    assert res.json()["status"] == "pending"
    assert res.json()["price"] == 3000


async def test_booking_overlap(client, room, guest_headers):
    today = date.today()
    check_in_1 = today + timedelta(days=5)
    check_out_1 = today + timedelta(days=8)

    booking_1 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in_1.isoformat(),
            "check_out": check_out_1.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )

    assert booking_1.status_code == 201

    check_in_2 = today + timedelta(days=6)
    check_out_2 = today + timedelta(days=9)

    booking_2 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in_2.isoformat(),
            "check_out": check_out_2.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_2.status_code == 409
    assert booking_2.json()["detail"] == "Your booking date overlaps with another one"


async def test_booking_same_day_turnover(client, room, guest_headers):
    today = date.today()
    check_in_1 = today + timedelta(days=5)
    check_out_1 = today + timedelta(days=8)

    check_in_2 = today + timedelta(days=8)
    check_out_2 = today + timedelta(days=10)

    booking_1 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in_1.isoformat(),
            "check_out": check_out_1.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_1.status_code == 201

    booking_2 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in_2.isoformat(),
            "check_out": check_out_2.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_2.status_code == 201


async def test_many_guests(client, room, guest_headers):
    today = date.today()
    check_in = today + timedelta(days=5)
    check_out = today + timedelta(days=8)
    places = 10

    res = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": places,
        },
        headers=guest_headers,
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Too many guests"


async def test_check_in_yesterday(client, room, guest_headers):
    today = date.today()
    check_in = today - timedelta(days=1)
    check_out = today + timedelta(days=2)
    places = 1

    res = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": places,
        },
        headers=guest_headers,
    )

    assert res.status_code == 400
    assert res.json()["detail"] == "Date of booking is not correct"


async def test_cancel_frees_dates(client, room, guest_headers):
    today = date.today()
    check_in = today + timedelta(days=5)
    check_out = today + timedelta(days=8)

    booking_1 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_1.status_code == 201

    cancel_booking = await client.post(
        f"/bookings/{booking_1.json()['id']}/cancel",
        headers=guest_headers,
    )
    assert cancel_booking.status_code == 200
    assert cancel_booking.json()["status"] == "cancelled"

    booking_2 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_2.status_code == 201
    assert booking_2.json()["status"] == "pending"


async def test_cannot_cancel_foreign_booking(
    client, room, guest_headers, other_guest_headers
):
    today = date.today()
    check_in = today + timedelta(days=5)
    check_out = today + timedelta(days=8)

    booking_1 = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking_1.status_code == 201

    cancel_booking = await client.post(
        f"/bookings/{booking_1.json()['id']}/cancel",
        headers=other_guest_headers,
    )
    assert cancel_booking.status_code == 404
    assert cancel_booking.json()["detail"] == "Booking not found"

    get_bookings = await client.get("/bookings", headers=guest_headers)
    assert get_bookings.status_code == 200
    assert len(get_bookings.json()) == 1
    assert get_bookings.json()[0]["status"] == "pending"


async def test_double_pay(client, room, guest_headers):
    today = date.today()
    check_in = today + timedelta(days=5)
    check_out = today + timedelta(days=8)

    booking = await client.post(
        "/bookings",
        json={
            "room_id": room.id,
            "check_in": check_in.isoformat(),
            "check_out": check_out.isoformat(),
            "places": 1,
        },
        headers=guest_headers,
    )
    assert booking.status_code == 201

    pay_booking = await client.post(
        f"/bookings/{booking.json()['id']}/pay", headers=guest_headers
    )
    assert pay_booking.status_code == 200
    assert pay_booking.json()["status"] == "confirmed"
    assert pay_booking.json()["expires_at"] is None

    pay_booking_again = await client.post(
        f"/bookings/{booking.json()['id']}/pay", headers=guest_headers
    )
    assert pay_booking_again.status_code == 409
    assert pay_booking_again.json()["detail"] == "Booking can't be paid for"

    get_booking = await client.get("/bookings", headers=guest_headers)
    assert get_booking.status_code == 200
    assert len(get_booking.json()) == 1
    assert get_booking.json()[0]["status"] == "confirmed"
