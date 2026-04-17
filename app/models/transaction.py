from sqlalchemy import Column, Integer, String, Float, DateTime, Enum
from sqlalchemy.sql import func
import enum
from app.db.database import Base

class CategoryEnum(enum.Enum):
    food_and_dining = "food_and_dining"
    restaurants = "restaurants"
    rent = "rent"
    shopping = "shopping"
    groceries = "groceries"
    medical = "medical"
    netflix = "netflix"
    recharge = "recharge"
    travel = "travel"
    skin_and_bodycare = "skin_and_bodycare"
    fun_activities = "fun_activities"
    other = "other"

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    category = Column(Enum(CategoryEnum), nullable=False)
    note = Column(String, nullable=True)
    date = Column(DateTime, server_default=func.now())
    created_at = Column(DateTime, server_default=func.now())