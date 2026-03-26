import requests
from datetime import datetime
from decimal import Decimal
from sqlalchemy.orm import Session
from models.customer import Customer

MOCK_SERVER_URL = "http://mock-server:5000"

def fetch_all_customers_from_mock():
    """Fetch all customers from Flask mock server with pagination handling"""
    all_customers = []
    page = 1
    limit = 10
    
    while True:
        try:
            response = requests.get(
                f"{MOCK_SERVER_URL}/api/customers",
                params={'page': page, 'limit': limit},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            customers = data.get('data', [])
            if not customers:
                break
                
            all_customers.extend(customers)
            
            # Check if we've fetched all records
            if len(all_customers) >= data.get('total', 0):
                break
                
            page += 1
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error fetching from mock server: {str(e)}")
    
    return all_customers

def upsert_customer(db: Session, customer_data: dict):
    """Upsert customer into database (insert or update if exists)"""
    try:
        # Parse date fields
        date_of_birth = None
        if customer_data.get('date_of_birth'):
            date_of_birth = datetime.strptime(
                customer_data['date_of_birth'], 
                '%Y-%m-%d'
            ).date()
        
        created_at = None
        if customer_data.get('created_at'):
            created_at = datetime.strptime(
                customer_data['created_at'],
                '%Y-%m-%dT%H:%M:%S'
            )
        
        # Parse account balance
        account_balance = None
        if customer_data.get('account_balance') is not None:
            account_balance = Decimal(str(customer_data['account_balance']))
        
        # Check if customer exists
        existing_customer = db.query(Customer).filter(
            Customer.customer_id == customer_data['customer_id']
        ).first()
        
        if existing_customer:
            # Update existing customer
            existing_customer.first_name = customer_data.get('first_name')
            existing_customer.last_name = customer_data.get('last_name')
            existing_customer.email = customer_data.get('email')
            existing_customer.phone = customer_data.get('phone')
            existing_customer.address = customer_data.get('address')
            existing_customer.date_of_birth = date_of_birth
            existing_customer.account_balance = account_balance
            existing_customer.created_at = created_at
        else:
            # Create new customer
            new_customer = Customer(
                customer_id=customer_data['customer_id'],
                first_name=customer_data.get('first_name'),
                last_name=customer_data.get('last_name'),
                email=customer_data.get('email'),
                phone=customer_data.get('phone'),
                address=customer_data.get('address'),
                date_of_birth=date_of_birth,
                account_balance=account_balance,
                created_at=created_at
            )
            db.add(new_customer)
        
        db.commit()
        return True
        
    except Exception as e:
        db.rollback()
        raise Exception(f"Error upserting customer {customer_data.get('customer_id')}: {str(e)}")

def ingest_customers(db: Session):
    """Main ingestion function - fetch and upsert all customers"""
    customers = fetch_all_customers_from_mock()
    records_processed = 0
    errors = []
    
    for customer_data in customers:
        try:
            upsert_customer(db, customer_data)
            records_processed += 1
        except Exception as e:
            errors.append(str(e))
    
    return {
        'records_processed': records_processed,
        'total_fetched': len(customers),
        'errors': errors
    }
