class EmailAlreadyExistsError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class InvalidAuthTokenError(Exception):
    pass


class RoomAlreadyExistsError(Exception):
    pass


class RoomNotFoundError(Exception):
    pass


class RoomNotAvailableError(Exception):
    pass


class TooManyGuestsError(Exception):
    pass


class InvalidBookingDatesError(Exception):
    pass


class BookingConflictError(Exception):
    pass


class BookingNotFoundError(Exception):
    pass


class BookingNotPayableError(Exception):
    pass


class BookingAlreadyCancelledError(Exception):
    pass


class PermissionDeniedError(Exception):
    pass
