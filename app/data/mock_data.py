"""Seed data used to pre-populate the in-memory store on application startup.

These records provide a realistic out-of-the-box demo experience and are
also referenced by the test fixtures to ensure deterministic test runs.
"""

from typing import Any

INITIAL_CUSTOMERS: list[dict[str, Any]] = [
    {
        "first_name": "Alice",
        "last_name": "Johnson",
        "email": "alice.johnson@example.com",
        "phone": "+1-202-555-0101",
        "address": "100 Main St",
        "city": "New York",
        "country": "United States",
    },
    {
        "first_name": "Bob",
        "last_name": "Smith",
        "email": "bob.smith@example.com",
        "phone": "+44-20-7946-0958",
        "address": "221B Baker Street",
        "city": "London",
        "country": "United Kingdom",
    },
    {
        "first_name": "Clara",
        "last_name": "Mueller",
        "email": "clara.mueller@example.com",
        "phone": "+49-30-1234567",
        "address": "Unter den Linden 1",
        "city": "Berlin",
        "country": "Germany",
    },
    {
        "first_name": "David",
        "last_name": "Tanaka",
        "email": "david.tanaka@example.com",
        "phone": "+81-3-1234-5678",
        "address": "1-1 Chiyoda",
        "city": "Tokyo",
        "country": "Japan",
    },
    {
        "first_name": "Eva",
        "last_name": "Garcia",
        "email": "eva.garcia@example.com",
        "phone": "+34-91-123-4567",
        "address": "Gran Via 28",
        "city": "Madrid",
        "country": "Spain",
    },
]
