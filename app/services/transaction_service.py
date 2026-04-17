from sqlalchemy.orm import Session
from sqlalchemy import func,extract
from app.models.transaction import Transaction,CategoryEnum
from app.schemas.transaction import TransactionCreate, TransactionResponse
from datetime import datetime
import calendar

def create_transaction(db:Session,transaction: TransactionCreate):
    db_transaction=Transaction(
        amount=transaction.amount,
        category=transaction.category,
        note=transaction.note,
        date=transaction.date or datetime.now()
    )
    db.add(db_transaction)
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

def get_transactions(db: Session, month: int, year: int, page: int = 1, page_size: int = 20):
    offset = (page - 1) * page_size
    return db.query(Transaction).filter(
        extract('month', Transaction.date) == month,
        extract('year', Transaction.date) == year
    ).offset(offset).limit(page_size).all()

def get_total_spent(db:Session,month:int,year:int):
    result=db.query(func.sum(Transaction.amount)).filter(
        extract('month',Transaction.date)==month,
        extract('year',Transaction.date)==year,
    ).scalar()
    return result or 0.0

def get_category_breakdown(db:Session,month:int,year:int):
    results=db.query(Transaction.category,func.sum(Transaction.amount).label('total')).filter(
        extract('month',Transaction.date)==month,
        extract('year',Transaction.date)==year
    ).group_by(Transaction.category).all()
    return {r.category.value:r.total for r in results}

def get_biggest_splurge(db:Session,month:int,year:int):
    return db.query(Transaction).filter(
        extract('month',Transaction.date)==month,
        extract('year',Transaction.date)==year
    ).order_by(Transaction.amount.desc()).first()
    
def get_average_daily_spent(db:Session,month:int,year:int):
    total_spent=get_total_spent(db,month,year)
    days_in_month = calendar.monthrange(year, month)[1]
    return round(total_spent / days_in_month, 2) if days_in_month else 0.0

def delete_transaction(db:Session,transaction_id:int):
    transaction=db.query(Transaction).filter(Transaction.id==transaction_id).first()
    if transaction:
        db.delete(transaction)
        db.commit()
        return True
    return False