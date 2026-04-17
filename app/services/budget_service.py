from sqlalchemy.orm import Session
from app.models.budget import Budget
from app.schemas.budget import BudgetCreate
from app.services.transaction_service import get_total_spent
from datetime import datetime
import calendar

def create_or_update_budget(db: Session, budget: BudgetCreate):
    existing = db.query(Budget).filter(
        Budget.month == budget.month,
        Budget.year == budget.year
    ).first()

    if existing:
        existing.amount = budget.amount
        existing.carried_forward = max(0,budget.carried_forward)
        db.commit()
        db.refresh(existing)
        return existing

    db_budget = Budget(
        amount=budget.amount,
        month=budget.month,
        year=budget.year,
        carried_forward=budget.carried_forward
    )
    db.add(db_budget)
    db.commit()
    db.refresh(db_budget)
    return db_budget

def get_budget(db: Session, month: int, year: int):
    return db.query(Budget).filter(
        Budget.month == month,
        Budget.year == year
    ).first()

def get_budget_summary(db: Session, month: int, year: int):
    budget = get_budget(db, month, year)
    if not budget:
        return None

    total_budget = budget.amount + budget.carried_forward
    total_spent = get_total_spent(db, month, year)
    remaining = total_budget - total_spent
    percentage_used = (total_spent / total_budget * 100) if total_budget else 0

    # days calculation
    today = datetime.now()
    days_in_month = calendar.monthrange(year, month)[1]
    if month == today.month and year == today.year:
        days_passed = today.day
    else:
        days_passed = days_in_month
    days_remaining = days_in_month - days_passed

    # daily allowance
    daily_allowance = max(0, round(remaining / days_remaining, 2)) if days_remaining > 0 else 0.0
    # spending velocity
    avg_daily_spend = round(total_spent / days_passed, 2) if days_passed > 0 else 0
    projected_total = round(avg_daily_spend * days_in_month, 2)
    projected_overshoot = round(projected_total - total_budget, 2)

    # witty warning
    warning = get_warning(percentage_used)

    return {
        "total_budget": total_budget,
        "total_spent": total_spent,
        "remaining": remaining,
        "percentage_used": round(percentage_used, 2),
        "daily_allowance": daily_allowance,
        "avg_daily_spend": avg_daily_spend,
        "projected_total": projected_total,
        "projected_overshoot": projected_overshoot if projected_overshoot > 0 else 0,
        "days_remaining": days_remaining,
        "warning": warning
    }

def get_warning(percentage_used: float):
    if percentage_used >= 100:
        return "Budget's dead. You did this 💀"
    elif percentage_used >= 95:
        return "STOP. Put the wallet down. 🚨"
    elif percentage_used >= 80:
        return "You're burning fast 🔥 pump the brakes!"
    elif percentage_used >= 50:
        return "Halfway through, easy there! 🙂"
    else:
        return "You're doing great, keep it up! ✅"

def carry_forward_to_next_month(db: Session, month: int, year: int):
    budget = get_budget(db, month, year)
    if not budget:
        return None

    total_spent = get_total_spent(db, month, year)
    total_budget = budget.amount + budget.carried_forward
    savings = total_budget - total_spent

    # next month calculation
    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    next_budget = BudgetCreate(
        amount=budget.amount,
        month=next_month,
        year=next_year,
        carried_forward=savings if savings > 0 else 0.0
    )

    return create_or_update_budget(db, next_budget)
