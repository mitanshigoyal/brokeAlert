from pydantic import BaseModel

class BudgetCreate(BaseModel):
    amount: float
    month: int
    year: int
    carried_forward: float = 0.0

class BudgetResponse(BaseModel):
    id: int
    amount: float
    month: int
    year: int
    carried_forward: float
    
    class Config:
        from_attributes = True

class BudgetSummaryResponse(BaseModel):
    total_budget: float
    total_spent: float
    remaining: float
    percentage_used: float
    daily_allowance: float
    avg_daily_spend: float
    projected_total: float
    projected_overshoot: float
    days_remaining: int
    warning: str