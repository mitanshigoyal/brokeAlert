from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.database import get_db
from app.schemas.budget import BudgetCreate, BudgetResponse, BudgetSummaryResponse
from app.services import budget_service

router = APIRouter()


# Create or update budget
@router.post("/", response_model=BudgetResponse)
def set_budget(budget: BudgetCreate, db: Session = Depends(get_db)):
    return budget_service.create_or_update_budget(db, budget)


# Get budget summary
@router.get("/summary", response_model=BudgetSummaryResponse)
def get_budget_summary(
    month: int = Query(None, ge=1, le=12),
    year: int = Query(None, ge=2000, le=2100),
    db: Session = Depends(get_db)
):
    today = datetime.now()

    month = month if month is not None else today.month
    year = year if year is not None else today.year

    summary = budget_service.get_budget_summary(db, month, year)

    if not summary:
        raise HTTPException(status_code=404, detail="No budget set for this month")

    return summary


# Carry forward savings
@router.post("/carry-forward", response_model=BudgetResponse)
def carry_forward(
    month: int = Query(..., ge=1, le=12),
    year: int = Query(..., ge=2000, le=2100),
    db: Session = Depends(get_db)
):
    # Prevent future month misuse
    today = datetime.now()
    if (year, month) > (today.year, today.month):
        raise HTTPException(status_code=400, detail="Cannot carry forward future budgets")

    result = budget_service.carry_forward_to_next_month(db, month, year)

    if not result:
        raise HTTPException(status_code=404, detail="No budget found for this month")

    return result