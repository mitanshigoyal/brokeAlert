from pydantic import BaseModel
from datetime import datetime
from typing import Optional,Dict
from app.models.transaction import CategoryEnum

class TransactionCreate(BaseModel):
    amount: float
    category: CategoryEnum
    note: Optional[str] = None
    date: Optional[datetime] = None

class TransactionResponse(BaseModel):
    id: int
    amount: float
    category: CategoryEnum
    note: Optional[str]
    date: datetime

    class Config:
        from_attributes = True

class SummaryResponse(BaseModel):
    total_spent: float
    category_breakdown: Dict[str, float]
    biggest_splurge: Optional[TransactionResponse]
    avg_daily_spent: float