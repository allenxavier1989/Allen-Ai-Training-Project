"""Pytest fixtures shared across the test suite.

Two client fixtures are provided:

client
    Uses a fresh in-memory store seeded with the five mock customers
    from ``mock_data.py``.  Each test that requests this fixture gets its
    own isolated store instance so tests cannot interfere with each other.

empty_client
    Uses a completely empty store.  Useful for tests that need to start
    from a known-empty state (e.g. asserting a 404 on any ID lookup).
"""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.data.mock_data import INITIAL_CUSTOMERS
from app.data.store import CustomerStore
from app.dependencies import get_customer_service
from app.main import app
from app.models.customer import CustomerCreate
from app.services.customer_service import CustomerService


def _seeded_service() -> CustomerService:
    """Return a CustomerService backed by a store populated with mock data."""
    store = CustomerStore()
    for raw in INITIAL_CUSTOMERS:
        store.create(CustomerCreate(**raw))
    return CustomerService(store)


def _empty_service() -> CustomerService:
    """Return a CustomerService backed by an empty store."""
    return CustomerService(CustomerStore())


@pytest.fixture()
def client() -> TestClient:
    """Test client with five pre-seeded customers."""
    service = _seeded_service()
    app.dependency_overrides[get_customer_service] = lambda: service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def empty_client() -> TestClient:
    """Test client with no customers."""
    service = _empty_service()
    app.dependency_overrides[get_customer_service] = lambda: service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
