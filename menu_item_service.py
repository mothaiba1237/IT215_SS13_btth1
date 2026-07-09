from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Optional, Literal


class MenuItemCreate(BaseModel):
    dish_code: str
    dish_name: str
    calorie_count: int = Field(gt=0)
    price: float = Field(gt=0)
    status: Literal["AVAILABLE", "OUT_OF_STOCK"] = "AVAILABLE"

    @field_validator("dish_name")
    @classmethod
    def validate_name(cls, value):
        if not value.strip():
            raise ValueError("dish_name cannot be empty")
        return value


class MenuItemUpdate(BaseModel):
    dish_code: Optional[str] = None
    dish_name: Optional[str] = None
    calorie_count: Optional[int] = Field(default=None, gt=0)
    price: Optional[float] = Field(default=None, gt=0)
    status: Optional[Literal["AVAILABLE", "OUT_OF_STOCK"]] = None

    @field_validator("dish_name")
    @classmethod
    def validate_name(cls, value):
        if value is not None and not value.strip():
            raise ValueError("dish_name cannot be empty")
        return value


class MenuItemResponse(BaseModel):
    id: int
    dish_code: str
    dish_name: str
    calorie_count: int
    price: float
    status: str

    model_config = ConfigDict(from_attributes=True)