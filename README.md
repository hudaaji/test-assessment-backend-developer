# Customer Data Pipeline

A data pipeline with 3 Docker services: Flask mock server, FastAPI ingestion pipeline, and PostgreSQL storage.

## Architecture

```
Flask Mock Server (port 5000)
        │
        │  HTTP + pagination
        ▼
FastAPI Pipeline Service (port 8000)
        │
        │  SQLAlchemy upsert
        ▼
   PostgreSQL (port 5432)
```

## Prerequisites

- Docker Desktop (running)
- docker-compose

## Quick Start

```bash
# Start all services
docker compose up -d

# Check all services are healthy
docker compose ps
```

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py                   # Flask REST API
│   ├── data/
│   │   └── customers.json       # 20 mock customers
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py                  # FastAPI app + endpoints
    ├── database.py              # SQLAlchemy engine & session
    ├── models/
    │   └── customer.py          # Customer ORM model
    ├── services/
    │   └── ingestion.py         # Fetch + upsert pipeline logic
    ├── Dockerfile
    └── requirements.txt
```

## API Documentation

FastAPI provides interactive documentation at:

| URL | Description |
|-----|-------------|
| http://localhost:8000/docs | Swagger UI — interactive, try endpoints live |
| http://localhost:8000/redoc | ReDoc — clean readable API reference |
| http://localhost:8000/openapi.json | Raw OpenAPI schema (JSON) |

## API Reference

### Flask Mock Server (port 5000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/customers?page=1&limit=10` | Paginated customer list |
| GET | `/api/customers/{id}` | Single customer by ID |

**Response format:**
```json
{
  "data": [...],
  "total": 20,
  "page": 1,
  "limit": 10
}
```

### FastAPI Pipeline Service (port 8000)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| POST | `/api/ingest` | Fetch all Flask data and upsert into PostgreSQL |
| GET | `/api/customers?page=1&limit=10` | Paginated customers from DB |
| GET | `/api/customers/{id}` | Single customer from DB |

**Ingest response:**
```json
{
  "status": "success",
  "records_processed": 20
}
```

## Testing

```bash
# --- Flask Mock Server ---

# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl "http://localhost:5000/api/customers?page=1&limit=5"

# Get single customer
curl http://localhost:5000/api/customers/CUST-001

# Test 404
curl http://localhost:5000/api/customers/CUST-999

# --- FastAPI Pipeline Service ---

# Health check
curl http://localhost:8000/api/health

# Ingest all data from Flask into PostgreSQL
curl -X POST http://localhost:8000/api/ingest

# Get paginated customers from database
curl "http://localhost:8000/api/customers?page=1&limit=5"

# Get single customer from database
curl http://localhost:8000/api/customers/CUST-001

# Test 404
curl http://localhost:8000/api/customers/CUST-999
```

## Database

PostgreSQL stores customer data in the `customers` table:

| Column | Type | Notes |
|--------|------|-------|
| customer_id | VARCHAR(50) | Primary key |
| first_name | VARCHAR(100) | Not null |
| last_name | VARCHAR(100) | Not null |
| email | VARCHAR(255) | Not null |
| phone | VARCHAR(20) | |
| address | TEXT | |
| date_of_birth | DATE | |
| account_balance | DECIMAL(15,2) | |
| created_at | TIMESTAMP | |

## Useful Commands

```bash
# View logs for all services
docker compose logs -f

# View logs for a specific service
docker compose logs -f mock-server
docker compose logs -f pipeline-service

# Rebuild a specific service after code changes
docker compose up -d --build pipeline-service

# Stop all services
docker compose down

# Stop and wipe the database
docker compose down -v
```