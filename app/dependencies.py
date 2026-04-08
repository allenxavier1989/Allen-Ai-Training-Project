"""FastAPI dependency-injection providers.

The application-level store is a singleton (via ``lru_cache``) so all
requests share the same in-memory data.  Tests override
``get_customer_service`` to inject a fresh, isolated store per test.
"""

from __future__ import annotations

from functools import lru_cache

from fastapi import Depends

from app.data.mock_data import INITIAL_CUSTOMERS
from app.data.store import CustomerStore
from app.models.customer import CustomerCreate
from app.services.customer_service import CustomerService


@lru_cache(maxsize=1)
def get_customer_store() -> CustomerStore:
    """Return the application-scoped singleton store seeded with mock data."""
    store = CustomerStore()
    for raw in INITIAL_CUSTOMERS:
        store.create(CustomerCreate(**raw))
    return store


def get_customer_service(
    store: CustomerStore = Depends(get_customer_store),
) -> CustomerService:
    """Provide a :class:`CustomerService` bound to the application store."""
    return CustomerService(store)
