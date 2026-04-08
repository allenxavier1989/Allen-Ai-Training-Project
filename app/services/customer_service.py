"""Business-logic layer for customer CRUD operations.

The service sits between the HTTP layer (routes) and the persistence layer
(store).  It is responsible for:
  - Raising appropriate HTTP exceptions on validation / business-rule failures.
  - Mapping raw store dicts to validated Pydantic response models.
"""

from __future__ import annotations

from fastapi import HTTPException, status

from app.data.store import CustomerStore
from app.models.customer import (
    CustomerCreate,
    CustomerListResponse,
    CustomerResponse,
    CustomerUpdate,
)


class CustomerService:
    """Orchestrates validation and persistence for the customer resource."""

    def __init__(self, store: CustomerStore) -> None:
        self.store = store

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _get_or_404(self, customer_id: int) -> dict:
        record = self.store.get_by_id(customer_id)
        if record is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with ID {customer_id} not found.",
            )
        return record

    def _assert_email_unique(
        self, email: str, exclude_id: int | None = None
    ) -> None:
        if self.store.email_exists(email, exclude_id=exclude_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"A customer with email '{email}' already exists.",
            )

    # ------------------------------------------------------------------
    # CRUD operations
    # ------------------------------------------------------------------

    def list_customers(
        self,
        skip: int = 0,
        limit: int = 100,
        search: str = "",
    ) -> CustomerListResponse:
        """Return a paginated, optionally searched list of customers."""
        records = self.store.get_all(skip=skip, limit=limit, search=search)
        total = self.store.count_all(search=search)
        return CustomerListResponse(
            total=total,
            skip=skip,
            limit=limit,
            data=[CustomerResponse(**r) for r in records],
        )

    def get_customer(self, customer_id: int) -> CustomerResponse:
        """Retrieve a single customer by ID; raises 404 if not found."""
        record = self._get_or_404(customer_id)
        return CustomerResponse(**record)

    def create_customer(self, data: CustomerCreate) -> CustomerResponse:
        """Create a new customer; raises 409 if email is already registered."""
        self._assert_email_unique(data.email)
        record = self.store.create(data)
        return CustomerResponse(**record)

    def update_customer(
        self, customer_id: int, data: CustomerUpdate
    ) -> CustomerResponse:
        """Partially update a customer; raises 404/409 on failure."""
        self._get_or_404(customer_id)
        if data.email is not None:
            self._assert_email_unique(data.email, exclude_id=customer_id)
        record = self.store.update(customer_id, data)
        return CustomerResponse(**record)  # type: ignore[arg-type]

    def delete_customer(self, customer_id: int) -> None:
        """Delete a customer; raises 404 if not found."""
        self._get_or_404(customer_id)
        self.store.delete(customer_id)
