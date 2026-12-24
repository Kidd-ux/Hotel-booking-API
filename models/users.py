from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import TYPE_CHECKING
from sqlalchemy import CheckConstraint

if TYPE_CHECKING:
    from bookings import Booking


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint("role in ('guest', 'admin')", name="role_only_allowed_values"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    hashed_password: Mapped[str]
    role: Mapped[str] = mapped_column(default="guest")

    bookings: Mapped[list["Booking"]] = relationship(back_populates="owner")
