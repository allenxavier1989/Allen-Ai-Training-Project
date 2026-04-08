"""Customer API route handlers.

All endpoints are mounted under ``/api/v1/customers`` (prefix set in main.py).
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, status

from app.dependencies import get_customer_service
from app.models.customer import (
    CustomerCreate,
    CustomerListResponse,
    CustomerResponse,
    CustomerUpdate,
)
from app.services.customer_service import CustomerService

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get(
    "/",
    response_model=CustomerListResponse,
    summary="List customers",
    description=(
        "Return a paginated list of customers. "
        "Optionally filter by a free-text *search* query matched against "
        "first name, last name, email, city, and country."
    ),
)
def list_customers(
    skip: int = Query(0, ge=0, description="Records to skip (pagination offset)"),
    limit: int = Query(100, ge=1, le=1000, description="Max records to return"),
    search: str = Query("", description="Free-text search term"),
    service: CustomerService = Depends(get_customer_service),
) -> CustomerListResponse:
    return service.list_customers(skip=skip, limit=limit, search=search)


@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a customer",
    description="Create a new customer record. Email must be unique.",
)
def create_customer(
    data: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    return service.create_customer(data)


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    summary="Get a customer",
    description="Retrieve a single customer by their numeric ID.",
)
def get_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    return service.get_customer(customer_id)


@router.patch(
    "/{customer_id}",
    response_model=CustomerResponse,
    summary="Update a customer",
    description=(
        "Partially update one or more fields on an existing customer. "
        "Only supplied fields are modified; all others remain unchanged."
    ),
)
def update_customer(
    customer_id: int,
    data: CustomerUpdate,
    service: CustomerService = Depends(get_customer_service),
) -> CustomerResponse:
    return service.update_customer(customer_id, data)


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
    description="Permanently delete a customer record by ID.",
)
def delete_customer(
    customer_id: int,
    service: CustomerService = Depends(get_customer_service),
) -> None:
    service.delete_customer(customer_id)
