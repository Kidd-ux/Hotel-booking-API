from pydantic import BaseModel, Field, ConfigDict


class RoomCreate(BaseModel):
    number: int = Field(gt=0)
    capacity: int = Field(gt=0)
    price_per_night: int = Field(gt=0)


class RoomRead(BaseModel):
    id: int
    number: int
    capacity: int
    price_per_night: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class RoomUpdate(BaseModel):
    number: int | None = Field(default=None, gt=0)
    capacity: int | None = Field(default=None, gt=0)
    price_per_night: int | None = Field(default=None, gt=0)
    is_active: bool | None = None
