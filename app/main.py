from fastapi import FastAPI
from app.api.routes import transaction, budget
from app.db.database import engine, Base
from app.models import transaction as transaction_model
from app.models import budget as budget_model

# create all tables in database
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BrokeAlert ",
    description="A mindful spending tracker that keeps you from going broke",
    version="1.0.0"
)

# include routers
app.include_router(
    transaction.router,
    prefix="/transactions",
    tags=["Transactions"]
)

app.include_router(
    budget.router,
    prefix="/budget",
    tags=["Budget"]
)

@app.get("/")
def root():
    return {"message": "Welcome to BrokeAlert .Don't go broke!"}