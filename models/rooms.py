from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from sqlalchemy import CheckConstraint

if TYPE_CHECKING:
    from bookings import Booking


class Room(Base):
    __tablename__ = "rooms"

    __table_args__ = (
        CheckConstraint("capacity > 0", name="capacity_more_than_0"),
        CheckConstraint("price_per_night > 0", name="price_per_night_more_than_0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(unique=True)
    capacity: Mapped[int]
    price_per_night: Mapped[int]
    is_active: Mapped[bool] = mapped_column(default=True)

    bookings: Mapped[list["Booking"]] = relationship(back_populates="room")
