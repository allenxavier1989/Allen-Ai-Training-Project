# Customer CRUD API

A production-ready **RESTful API** for managing customer records, built with [FastAPI](https://fastapi.tiangolo.com/).

Features:
- Full **CRUD** operations (Create, Read, Update, Delete)
- Input validation and serialization via **Pydantic v2**
- Email uniqueness enforcement
- Paginated list endpoint with free-text search
- Thread-safe, dependency-injected in-memory data store seeded with mock data
- Auto-generated **Swagger UI** and **ReDoc** documentation
- 40+ unit tests covering all endpoints, edge cases, and error paths

---

## Project Structure

```
Allen-Ai-Training-Project/
├── app/
│   ├── main.py                  # FastAPI app, middleware, router registration
│   ├── dependencies.py          # FastAPI dependency-injection providers
│   ├── models/
│   │   └── customer.py          # Pydantic request/response schemas
│   ├── routes/
│   │   └── customers.py         # HTTP endpoint handlers
│   ├── services/
│   │   └── customer_service.py  # Business logic (validation, CRUD orchestration)
│   └── data/
│       ├── store.py             # Thread-safe in-memory data store
│       └── mock_data.py         # Seed data (5 sample customers)
├── tests/
│   ├── conftest.py              # Pytest fixtures & dependency overrides
│   └── test_customers.py        # 40+ unit tests across 6 test classes
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1 — Install dependencies

```bash
pip install -r requirements.txt
```

### 2 — Run the development server

```bash
uvicorn app.main:app --reload
```

### 3 — Explore the interactive docs

| Interface     | URL                                    |
|---------------|----------------------------------------|
| Swagger UI    | http://localhost:8000/docs             |
| ReDoc         | http://localhost:8000/redoc            |
| OpenAPI JSON  | http://localhost:8000/openapi.json     |
| Health check  | http://localhost:8000/                 |

---

## API Reference

### Base path: `/api/v1/customers`

| Method   | Path             | Description                            | Success Code |
|----------|------------------|----------------------------------------|:------------:|
| `GET`    | `/`              | List customers (pagination + search)   | `200`        |
| `POST`   | `/`              | Create a new customer                  | `201`        |
| `GET`    | `/{id}`          | Retrieve a customer by ID              | `200`        |
| `PATCH`  | `/{id}`          | Partially update a customer            | `200`        |
| `DELETE` | `/{id}`          | Delete a customer                      | `204`        |

---

### `GET /api/v1/customers/`

List customers with optional pagination and search.

**Query parameters**

| Parameter | Type    | Default | Constraints | Description                                        |
|-----------|---------|:-------:|:-----------:|----------------------------------------------------|
| `skip`    | integer | `0`     | ≥ 0         | Number of records to skip                          |
| `limit`   | integer | `100`   | 1 – 1000    | Maximum records to return                          |
| `search`  | string  | `""`    | —           | Matched against first/last name, email, city, country |

**Response `200`**

```json
{
  "total": 5,
  "skip": 0,
  "limit": 100,
  "data": [
    {
      "id": 1,
      "first_name": "Alice",
      "last_name": "Johnson",
      "email": "alice.johnson@example.com",
      "phone": "+1-202-555-0101",
      "address": "100 Main St",
      "city": "New York",
      "country": "United States",
      "created_at": "2026-04-08T10:00:00Z",
      "updated_at": "2026-04-08T10:00:00Z"
    }
  ]
}
```

---

### `POST /api/v1/customers/`

Create a new customer.

**Request body**

```json
{
  "first_name": "Jane",
  "last_name": "Doe",
  "email": "jane.doe@example.com",
  "phone": "+1-800-555-0199",
  "address": "500 Oak Ave",
  "city": "Chicago",
  "country": "United States"
}
```

**Responses**

| Code  | Reason                                  |
|-------|-----------------------------------------|
| `201` | Customer created — returns full record  |
| `409` | Email already registered                |
| `422` | Validation error (invalid fields)       |

---

### `GET /api/v1/customers/{id}`

Retrieve a single customer.

**Responses**

| Code  | Reason              |
|-------|---------------------|
| `200` | Customer found      |
| `404` | ID does not exist   |

---

### `PATCH /api/v1/customers/{id}`

Partially update a customer. All fields are optional; only supplied fields are modified.

**Request body** *(example — update city and phone only)*

```json
{
  "city": "Austin",
  "phone": "+1-512-555-0100"
}
```

**Responses**

| Code  | Reason                                        |
|-------|-----------------------------------------------|
| `200` | Updated record returned                       |
| `404` | Customer not found                            |
| `409` | New email is already used by another customer |
| `422` | Validation error                              |

---

### `DELETE /api/v1/customers/{id}`

Permanently delete a customer.

**Responses**

| Code  | Reason              |
|-------|---------------------|
| `204` | Deleted (no body)   |
| `404` | ID does not exist   |

---

## Customer Schema

| Field        | Type             | Constraints                          | Notes              |
|--------------|------------------|--------------------------------------|--------------------|
| `id`         | integer          | auto-assigned                        | Read-only          |
| `first_name` | string           | 1–100 characters                     | Required           |
| `last_name`  | string           | 1–100 characters                     | Required           |
| `email`      | string (email)   | valid format, unique across store    | Required           |
| `phone`      | string           | 7–20 chars; digits, spaces, `+-()[]` | Required           |
| `address`    | string           | 1–250 characters                     | Required           |
| `city`       | string           | 1–100 characters                     | Required           |
| `country`    | string           | 2–100 characters                     | Required           |
| `created_at` | datetime (UTC)   | auto-assigned                        | Read-only          |
| `updated_at` | datetime (UTC)   | auto-updated on PATCH                | Read-only          |

---

## Running Tests

```bash
pytest tests/ -v
```

**Expected output (abridged)**

```
tests/test_customers.py::TestHealthCheck::test_root_returns_200 PASSED
tests/test_customers.py::TestHealthCheck::test_root_status_field PASSED
tests/test_customers.py::TestListCustomers::test_returns_200 PASSED
...
tests/test_customers.py::TestDeleteCustomer::test_empty_store_delete_returns_404 PASSED

40 passed in 0.80s
```

Run with coverage:

```bash
pip install pytest-cov
pytest tests/ --cov=app --cov-report=term-missing
```

---

## Architecture Notes

| Layer        | Module                          | Responsibility                                    |
|--------------|---------------------------------|---------------------------------------------------|
| **Model**    | `app/models/customer.py`        | Pydantic schemas, validation rules                |
| **Store**    | `app/data/store.py`             | Thread-safe in-memory persistence                 |
| **Service**  | `app/services/customer_service.py` | Business rules, HTTP exception mapping         |
| **Route**    | `app/routes/customers.py`       | HTTP endpoint declarations, query-param parsing   |
| **DI**       | `app/dependencies.py`           | FastAPI dependency providers (overridable in tests)|

The dependency-injection design allows tests to swap in a fresh, isolated store per test via `app.dependency_overrides`, ensuring zero state leakage between test cases.
