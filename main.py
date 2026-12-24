from fastapi import FastAPI, Request
from routers.users_router import router as user_router
from routers.rooms_router import router as room_router
from routers.bookings_router import router as booking_router
from routers.admin_router import router as admin_router
from fastapi.responses import JSONResponse
from exceptions import (
    EmailAlreadyExistsError,
    InvalidCredentialsError,
    InvalidAuthTokenError,
    RoomAlreadyExistsError,
    RoomNotFoundError,
    RoomNotAvailableError,
    TooManyGuestsError,
    InvalidBookingDatesError,
    BookingConflictError,
    BookingNotFoundError,
    BookingNotPayableError,
    BookingAlreadyCancelledError,
    PermissionDeniedError,
)

app = FastAPI()

app.include_router(admin_router)
app.include_router(user_router)
app.include_router(room_router)
app.include_router(booking_router)


@app.exception_handler(EmailAlreadyExistsError)
async def email_already_exists_error(req: Request, exc: EmailAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": "Email already exists"})


@app.exception_handler(InvalidCredentialsError)
async def invalid_credentials_error(req: Request, exc: InvalidCredentialsError):
    return JSONResponse(
        status_code=401, content={"detail": "Invalid email or password"}
    )


@app.exception_handler(InvalidAuthTokenError)
async def invalid_auth_token_error(req: Request, exc: InvalidAuthTokenError):
    return JSONResponse(status_code=401, content={"detail": "Invalid or expired token"})


@app.exception_handler(RoomAlreadyExistsError)
async def room_already_exists_error(req: Request, exc: RoomAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": "Room already exists"})


@app.exception_handler(RoomNotFoundError)
async def room_not_found_error(req: Request, exc: RoomNotFoundError):
    return JSONResponse(status_code=404, content={"detail": "Room not found"})


@app.exception_handler(RoomNotAvailableError)
async def room_available_error(req: Request, exc: RoomNotAvailableError):
    return JSONResponse(status_code=409, content={"detail": "Room is not available"})


@app.exception_handler(TooManyGuestsError)
async def too_many_quests_error(req: Request, exc: TooManyGuestsError):
    return JSONResponse(status_code=400, content={"detail": "Too many guests"})


@app.exception_handler(InvalidBookingDatesError)
async def invalid_booking_dates_error(req: Request, exc: InvalidBookingDatesError):
    return JSONResponse(
        status_code=400, content={"detail": "Date of booking is not correct"}
    )


@app.exception_handler(BookingConflictError)
async def booking_conflict_error(req: Request, exc: BookingConflictError):
    return JSONResponse(
        status_code=409,
        content={"detail": "Your booking date overlaps with another one"},
    )


@app.exception_handler(BookingNotFoundError)
async def booking_not_found_error(req: Request, exc: BookingNotFoundError):
    return JSONResponse(status_code=404, content={"detail": "Booking not found"})


@app.exception_handler(BookingNotPayableError)
async def booking_not_payable_error(req: Request, exc: BookingNotPayableError):
    return JSONResponse(
        status_code=409, content={"detail": "Booking can't be paid for"}
    )


@app.exception_handler(BookingAlreadyCancelledError)
async def booking_already_cancelled_error(
    req: Request, exc: BookingAlreadyCancelledError
):
    return JSONResponse(
        status_code=409, content={"detail": "Booking already cancelled"}
    )


@app.exception_handler(PermissionDeniedError)
async def permission_denied_error(req: Request, exc: PermissionDeniedError):
    return JSONResponse(status_code=403, content={"detail": "Admin access required"})
