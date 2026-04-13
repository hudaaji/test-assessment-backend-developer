from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_pipeline


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Customer Data Pipeline",
    description="Ingests customer data from Flask mock server into PostgreSQL and exposes query endpoints.",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "healthy", "service": "pipeline-service"}


@app.post("/api/ingest", tags=["Pipeline"])
def ingest(db: Session = Depends(get_db)):
    """Fetch all customers from Flask mock server and upsert into PostgreSQL."""
    try:
        result = ingest_pipeline(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers", tags=["Customers"])
def list_customers(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    """Return paginated list of customers from the database."""
    if page < 1:
        page = 1
    if limit < 1:
        limit = 10

    total = db.query(Customer).count()
    offset = (page - 1) * limit
    customers = db.query(Customer).offset(offset).limit(limit).all()

    return {
        "data": [c.to_dict() for c in customers],
        "total": total,
        "page": page,
        "limit": limit,
    }


@app.get("/api/customers/{customer_id}", tags=["Customers"])
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """Return a single customer by ID, or 404 if not found."""
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail=f"Customer '{customer_id}' not found")
    return customer.to_dict()