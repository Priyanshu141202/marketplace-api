from pydantic import BaseModel, Field
from datetime import datetime
from decimal import Decimal
from app.models.order import OrderStatus

class OrderCreate(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)

class OrderOut(BaseModel):
    id: int
    buyer_id: int
    product_id: int
    quantity: int
    total_price: Decimal
    status: OrderStatus
    created_at: datetime

    class Config:
        from_attributes = True