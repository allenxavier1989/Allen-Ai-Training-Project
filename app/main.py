"""FastAPI application factory and entry point.

Run with:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.customers import router as customers_router

app = FastAPI(
    title="Customer CRUD API",
    description=(
        "A RESTful API for managing customer records built with **FastAPI**. "
        "Supports full CRUD operations backed by a thread-safe in-memory store "
        "seeded with mock data for demonstration and testing purposes.\n\n"
        "Interactive docs: [Swagger UI](/docs) · [ReDoc](/redoc)"
    ),
    version="1.0.0",
    contact={
        "name": "Backend Team",
        "email": "api-team@example.com",
    },
    license_info={"name": "MIT"},
    openapi_tags=[
        {
            "name": "customers",
            "description": "Create, read, update, and delete customer records.",
        },
        {
            "name": "health",
            "description": "Application health-check endpoint.",
        },
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(customers_router, prefix="/api/v1")


@app.get("/", tags=["health"], summary="Health check")
def root() -> dict:
    """Return a simple liveness indicator."""
    return {"status": "ok", "message": "Customer CRUD API is running."}
