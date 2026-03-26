from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_customers
import uvicorn

app = FastAPI(
    title="Customer Data Pipeline",
    description="API for ingesting and querying customer data",
    version="1.0.0",
    docs_url="/apidocs/"
)

# Initialize database on startup
@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/", summary="Root endpoint", tags=["System"])
def root():
    """Returns basic API information"""
    return {"message": "Customer Data Pipeline API", "version": "1.0"}

@app.post("/api/ingest", summary="Ingest customer data", tags=["Ingestion"])
def ingest_data(db: Session = Depends(get_db)):
    """
    Fetch all data from Flask mock server and upsert into PostgreSQL
    """
    try:
        result = ingest_customers(db)
        
        if result['errors']:
            return {
                "status": "partial_success",
                "records_processed": result['records_processed'],
                "total_fetched": result['total_fetched'],
                "errors": result['errors']
            }, 207
        
        return {
            "status": "success",
            "records_processed": result['records_processed']
        }, 200
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")

@app.get("/api/customers", summary="Get paginated list of customers", tags=["Customers"])
def get_customers(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    Get paginated customers from database
    """
    try:
        # Validate parameters
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        if limit > 100:
            limit = 100
        
        # Get total count
        total = db.query(Customer).count()
        
        # Calculate offset
        offset = (page - 1) * limit
        
        # Query customers
        customers = db.query(Customer).offset(offset).limit(limit).all()
        
        return {
            "data": [customer.to_dict() for customer in customers],
            "total": total,
            "page": page,
            "limit": limit
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.get("/api/customers/{customer_id}", summary="Get single customer by ID", tags=["Customers"])
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """
    Get single customer by ID
    """
    customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
    
    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Customer not found: {customer_id}"
        )
    
    return customer.to_dict()

@app.get("/api/health", summary="Health check endpoint", tags=["Health"])
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "fastapi-pipeline"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
