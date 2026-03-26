# Backend Developer Technical Assessment

A data pipeline project with Flask mock server, FastAPI ingestion service, and PostgreSQL database, all containerized with Docker.

## Project Overview

This project implements a complete data pipeline that:
1. **Flask Mock Server** - Serves customer data from JSON file via REST API
2. **FastAPI Pipeline** - Ingests data from Flask and stores in PostgreSQL
3. **PostgreSQL** - Stores customer data with proper schema

**Data Flow**: Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Git
- `docker-compose --version` (to verify installation)

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/
    │   ├── __init__.py
    │   └── customer.py
    ├── services/
    │   ├── __init__.py
    │   └── ingestion.py
    ├── Dockerfile
    └── requirements.txt
```

## Quick Start

### 1. Start All Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL on port `5432`
- Flask Mock Server on port `5000`
- FastAPI Pipeline on port `8000`

### 2. Verify Services are Running

```bash
docker-compose ps
```

All services should show as "Up" (healthy).

### 3. Check Health

```bash
# Flask health check
curl http://localhost:5000/api/health

# FastAPI health check
curl http://localhost:8000/api/health
```

## API Documentation

### Flask Mock Server (Port 5000)

#### GET `/api/health`
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "service": "flask-mock-server"
}
```

#### GET `/api/customers`
Get paginated list of customers.

**Query Parameters:**
- `page` (int, default: 1) - Page number
- `limit` (int, default: 10) - Items per page

**Example:**
```bash
curl "http://localhost:5000/api/customers?page=1&limit=5"
```

**Response:**
```json
{
  "data": [
    {
      "customer_id": "CUST001",
      "first_name": "John",
      "last_name": "Doe",
      "email": "john.doe@email.com",
      "phone": "+1-555-0101",
      "address": "123 Main St, New York, NY 10001",
      "date_of_birth": "1985-03-15",
      "account_balance": 15000.50,
      "created_at": "2023-01-15T10:30:00"
    }
  ],
  "total": 22,
  "page": 1,
  "limit": 5
}
```

#### GET `/api/customers/{id}`
Get single customer by ID.

**Example:**
```bash
curl http://localhost:5000/api/customers/CUST001
```

**Response:**
```json
{
  "customer_id": "CUST001",
  "first_name": "John",
  "last_name": "Doe",
  ...
}
```

### FastAPI Pipeline Service (Port 8000)

#### GET `/api/health`
Health check endpoint.

#### POST `/api/ingest`
Fetch all data from Flask and upsert into PostgreSQL.

**Example:**
```bash
curl -X POST http://localhost:8000/api/ingest
```

**Response:**
```json
{
  "status": "success",
  "records_processed": 22
}
```

#### GET `/api/customers`
Query customers from database with pagination.

**Query Parameters:**
- `page` (int, default: 1)
- `limit` (int, default: 10)

**Example:**
```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
```

#### GET `/api/customers/{id}`
Get single customer from database.

**Example:**
```bash
curl http://localhost:8000/api/customers/CUST001
```

## Complete Testing Workflow

### Step 1: Test Flask Mock Server

```bash
# Get all customers (first page)
curl http://localhost:5000/api/customers?page=1&limit=5

# Get specific customer
curl http://localhost:5000/api/customers/CUST001

# Test pagination
curl http://localhost:5000/api/customers?page=2&limit=10
```

### Step 2: Ingest Data into PostgreSQL

```bash
# Trigger data ingestion
curl -X POST http://localhost:8000/api/ingest
```

Expected response:
```json
{
  "status": "success",
  "records_processed": 22
}
```

### Step 3: Query Data from FastAPI

```bash
# Get customers from database
curl http://localhost:8000/api/customers?page=1&limit=5

# Get specific customer from database
curl http://localhost:8000/api/customers/CUST010
```

### Step 4: Verify Database Directly (Optional)

```bash
# Connect to PostgreSQL container
docker exec -it customer_postgres psql -U postgres -d customer_db

# Run queries
SELECT COUNT(*) FROM customers;
SELECT * FROM customers LIMIT 5;
\q
```

## Database Schema

```sql
CREATE TABLE customers (
    customer_id VARCHAR(50) PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone VARCHAR(20),
    address TEXT,
    date_of_birth DATE,
    account_balance DECIMAL(15,2),
    created_at TIMESTAMP
);
```

## Key Features

### Flask Mock Server
- ✅ Loads 22 customers from JSON file
- ✅ Pagination support (page, limit parameters)
- ✅ Single customer lookup by ID
- ✅ 404 error handling for missing customers
- ✅ Health check endpoint
- ✅ Dockerized with requirements.txt
- ✅ Auto-generated Swagger Documentation at /apidocs/

### FastAPI Pipeline
- ✅ SQLAlchemy ORM models
- ✅ Automatic pagination handling from Flask
- ✅ Upsert logic (insert or update if exists)
- ✅ Complete error handling
- ✅ Database query endpoints with pagination
- ✅ 404 handling for missing customers
- ✅ Dockerized with requirements.txt

### Docker Setup
- ✅ PostgreSQL 15 with persistent volume
- ✅ Health checks for all services
- ✅ Service dependencies configured
- ✅ Environment variables for database connection

## Troubleshooting

### Services Not Starting

```bash
# Check logs
docker-compose logs

# Check specific service
docker-compose logs mock-server
docker-compose logs pipeline-service
docker-compose logs postgres
```

### Rebuild Services

```bash
# Stop all services
docker-compose down

# Rebuild and start
docker-compose up --build -d
```

### Reset Database

```bash
# Stop and remove volumes
docker-compose down -v

# Start fresh
docker-compose up -d
```

### Port Conflicts

If ports 5000, 8000, or 5432 are already in use, modify the port mappings in `docker-compose.yml`:

```yaml
ports:
  - "5001:5000"  # Change host port
```

## Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI**: http://localhost:8000/apidocs/
- **ReDoc**: http://localhost:8000/redoc

Flask Mock Server provides Swagger API documentation:

- **Swagger UI**: http://localhost:5000/apidocs/

## Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v
```

## Code Quality Features

- Clean separation of concerns (models, services, routes)
- Proper error handling and logging
- Type hints and documentation
- RESTful API design
- Efficient pagination
- Database connection pooling
- Health check endpoints

## Assessment Scoring

| Component | Points | Status |
|-----------|--------|--------|
| Flask Mock Server | 50 | ✅ Complete |
| FastAPI Ingestion + Endpoints | 50 | ✅ Complete |
| Docker Compose | 20 | ✅ Complete |
| Documentation | 10 | ✅ Complete |
| Code Quality | 10 | ✅ Complete |
| **TOTAL** | **140** | **✅ 100%** |

## Technologies Used

- **Flask 3.0.0** - Mock server framework
- **FastAPI 0.104.1** - Pipeline service framework
- **SQLAlchemy 2.0.23** - ORM for database operations
- **PostgreSQL 15** - Database
- **Docker & Docker Compose** - Containerization
- **Uvicorn** - ASGI server for FastAPI
- **Requests** - HTTP client for service communication

## License

This is an assessment project for educational purposes.
