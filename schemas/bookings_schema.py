from pydantic import BaseModel, ConfigDict, Field, model_validator
from datetime import datetime, date


class BookingRead(BaseModel):
    id: int

    room_id: int
    owner_id: int

    check_in: date
    check_out: date

    places: int
    price: int
    status: str

    expires_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class BookingCreate(BaseModel):
    room_id: int = Field(gt=0)

    check_in: date
    check_out: date

    places: int = Field(gt=0)

    @model_validator(mode="after")
    def check_date(self):
        if self.check_out <= self.check_in:
            raise ValueError("The departure date must be later than the arrival date")
        return self
