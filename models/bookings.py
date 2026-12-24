from database import Base
from typing import TYPE_CHECKING
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, CheckConstraint
from datetime import date, datetime

if TYPE_CHECKING:
    from rooms import Room
    from users import User


class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        CheckConstraint(
            "status IN ('pending', 'confirmed', 'cancelled')",
            name="status_only_allowed_values",
        ),
        CheckConstraint("check_out > check_in", name="check_out_later_than_check_in"),
        CheckConstraint("places > 0", name="place_more_than_0"),
        CheckConstraint("price > 0", name="price_more_than_0"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    room_id: Mapped[int] = mapped_column(ForeignKey("rooms.id"))
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    check_in: Mapped[date]
    check_out: Mapped[date]

    places: Mapped[int]
    price: Mapped[int]

    status: Mapped[str] = mapped_column(default="pending")

    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    room: Mapped["Room"] = relationship(back_populates="bookings")
    owner: Mapped["User"] = relationship(back_populates="bookings")
