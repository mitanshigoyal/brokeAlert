from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.transaction import TransactionCreate, TransactionResponse, SummaryResponse
from app.services import transaction_service
from datetime import datetime
from typing import List

router = APIRouter()

def validate_month_year(month: int, year: int):
    if not (1 <= month <= 12):
        raise HTTPException(status_code=400, detail="Month must be between 1 and 12")
    if year < 2000 or year > 2100:
        raise HTTPException(status_code=400, detail="Year must be between 2000 and 2100")

@router.post("/", response_model=TransactionResponse)
def log_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    return transaction_service.create_transaction(db, transaction)

@router.get("/", response_model=List[TransactionResponse])
def get_transactions(
    month: int = None,
    year: int = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    today = datetime.now()
    month = month or today.month
    year = year or today.year
    validate_month_year(month, year)
    return transaction_service.get_transactions(db, month, year, page, page_size)

@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    transaction = transaction_service.delete_transaction(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {"message": "Transaction deleted successfully"}

@router.get("/summary", response_model=SummaryResponse)
def get_summary(month: int = None, year: int = None, db: Session = Depends(get_db)):
    today = datetime.now()
    month = month or today.month
    year = year or today.year
    validate_month_year(month, year)
    biggest_splurge = transaction_service.get_biggest_splurge(db, month, year)
    return {
        "total_spent": transaction_service.get_total_spent(db, month, year),
        "category_breakdown": transaction_service.get_category_breakdown(db, month, year),
        "biggest_splurge": biggest_splurge if biggest_splurge else None,
        "avg_daily_spent": transaction_service.get_average_daily_spent(db, month, year)
    }