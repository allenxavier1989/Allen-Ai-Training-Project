"""Thread-safe in-memory customer data store.

Simulates a database layer without any external dependencies.
All public methods acquire a lock to remain safe under concurrent access.
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from threading import Lock
from typing import Optional

from app.models.customer import CustomerCreate, CustomerUpdate


class CustomerStore:
    """In-memory repository for customer records.

    Internally keeps records in a dict keyed by integer ID.
    All returned dicts are deep copies so callers cannot mutate stored state.
    """

    def __init__(self) -> None:
        self._records: dict[int, dict] = {}
        self._next_id: int = 1
        self._lock: Lock = Lock()

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _copy(self, record: dict) -> dict:
        return copy.deepcopy(record)

    def _filter(self, records: list[dict], search: str) -> list[dict]:
        """Return records whose name/email/city/country contain *search*."""
        query = search.strip().lower()
        if not query:
            return records
        return [
            r
            for r in records
            if query in r["first_name"].lower()
            or query in r["last_name"].lower()
            or query in r["email"].lower()
            or query in r["city"].lower()
            or query in r["country"].lower()
        ]

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def count_all(self, search: str = "") -> int:
        """Count records, optionally filtered by *search*."""
        with self._lock:
            records = list(self._records.values())
        return len(self._filter(records, search))

    def get_all(self, skip: int = 0, limit: int = 100, search: str = "") -> list[dict]:
        """Return a paginated, optionally filtered list of records."""
        with self._lock:
            records = list(self._records.values())
        filtered = self._filter(records, search)
        return [self._copy(r) for r in filtered[skip : skip + limit]]

    def get_by_id(self, customer_id: int) -> Optional[dict]:
        """Return the record for *customer_id*, or ``None`` if absent."""
        with self._lock:
            record = self._records.get(customer_id)
        return self._copy(record) if record is not None else None

    def email_exists(self, email: str, exclude_id: Optional[int] = None) -> bool:
        """Return ``True`` if *email* is already registered.

        Pass *exclude_id* to allow a customer to keep their own e-mail
        during an update operation.
        """
        normalized = email.lower()
        with self._lock:
            return any(
                r["email"].lower() == normalized
                for cid, r in self._records.items()
                if cid != exclude_id
            )

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def create(self, data: CustomerCreate) -> dict:
        """Persist a new customer and return the stored record."""
        with self._lock:
            now = datetime.now(timezone.utc)
            record: dict = {
                "id": self._next_id,
                **data.model_dump(),
                "created_at": now,
                "updated_at": now,
            }
            self._records[self._next_id] = record
            self._next_id += 1
        return self._copy(record)

    def update(self, customer_id: int, data: CustomerUpdate) -> Optional[dict]:
        """Apply a partial update to an existing record.

        Returns the updated record, or ``None`` if *customer_id* is not found.
        """
        with self._lock:
            if customer_id not in self._records:
                return None
            record = self._records[customer_id]
            record.update(data.model_dump(exclude_none=True))
            record["updated_at"] = datetime.now(timezone.utc)
        return self._copy(record)

    def delete(self, customer_id: int) -> bool:
        """Remove a record by ID.  Returns ``True`` on success, ``False`` if not found."""
        with self._lock:
            if customer_id not in self._records:
                return False
            del self._records[customer_id]
        return True
