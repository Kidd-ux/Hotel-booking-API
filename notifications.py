import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def notify_booking_event(event: str, booking_id: int):
    logger.info(f"Booking_id: {booking_id}, event: {event}")
