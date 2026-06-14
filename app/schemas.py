from datetime import date, time
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel


class ConcreteRequestCreate(BaseModel):
    request_no: str
    object_name: str
    concrete_grade_id: int
    volume: Decimal
    delivery_date: date
    delivery_time: Optional[time] = None
    comment: Optional[str] = None


class ConcreteRequestRead(BaseModel):
    id: int
    request_no: str
    object_name: str
    concrete_grade_id: int
    volume: Decimal
    delivery_date: date
    delivery_time: Optional[time] = None
    status_code: str
    comment: Optional[str] = None

    class Config:
        from_attributes = True