from decimal import Decimal
from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class OrderCreate(BaseModel):
    user_id: int = Field(gt=0)
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    quantity: int
    total_price: Decimal
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)