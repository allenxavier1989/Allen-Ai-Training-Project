"""Unit tests for the Customer CRUD API.

Test organisation:
    TestHealthCheck      – root endpoint
    TestListCustomers    – GET /api/v1/customers/
    TestGetCustomer      – GET /api/v1/customers/{id}
    TestCreateCustomer   – POST /api/v1/customers/
    TestUpdateCustomer   – PATCH /api/v1/customers/{id}
    TestDeleteCustomer   – DELETE /api/v1/customers/{id}

Each test class is self-contained.  Fixtures (``client`` / ``empty_client``)
are defined in conftest.py and provide a fresh, isolated store per test.
"""

from __future__ import annotations

import time

import pytest
from fastapi.testclient import TestClient

BASE = "/api/v1/customers"

# ---------------------------------------------------------------------------
# Reusable payload for creating a brand-new customer (email not in mock data)
# ---------------------------------------------------------------------------
VALID_PAYLOAD: dict = {
    "first_name": "Test",
    "last_name": "User",
    "email": "test.user@example.com",
    "phone": "+1-800-555-0199",
    "address": "1 Test Lane",
    "city": "Test City",
    "country": "Testland",
}

RESPONSE_FIELDS = (
    "id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "address",
    "city",
    "country",
    "created_at",
    "updated_at",
)


# ===========================================================================
# Health check
# ===========================================================================


class TestHealthCheck:
    def test_root_returns_200(self, client: TestClient) -> None:
        resp = client.get("/")
        assert resp.status_code == 200

    def test_root_status_field(self, client: TestClient) -> None:
        assert client.get("/").json()["status"] == "ok"


# ===========================================================================
# GET /api/v1/customers/
# ===========================================================================


class TestListCustomers:
    def test_returns_200(self, client: TestClient) -> None:
        assert client.get(BASE + "/").status_code == 200

    def test_seeded_data_present(self, client: TestClient) -> None:
        body = client.get(BASE + "/").json()
        assert body["total"] == 5
        assert len(body["data"]) == 5

    def test_response_envelope_keys(self, client: TestClient) -> None:
        body = client.get(BASE + "/").json()
        for key in ("total", "skip", "limit", "data"):
            assert key in body

    def test_pagination_skip(self, client: TestClient) -> None:
        body = client.get(BASE + "/?skip=3").json()
        assert len(body["data"]) == 2
        assert body["skip"] == 3

    def test_pagination_limit(self, client: TestClient) -> None:
        body = client.get(BASE + "/?limit=2").json()
        assert len(body["data"]) == 2
        assert body["limit"] == 2

    def test_pagination_skip_and_limit(self, client: TestClient) -> None:
        body = client.get(BASE + "/?skip=1&limit=2").json()
        assert len(body["data"]) == 2

    def test_skip_beyond_total_returns_empty(self, client: TestClient) -> None:
        body = client.get(BASE + "/?skip=100").json()
        assert body["data"] == []

    def test_search_by_first_name(self, client: TestClient) -> None:
        body = client.get(BASE + "/?search=alice").json()
        assert body["total"] == 1
        assert body["data"][0]["first_name"] == "Alice"

    def test_search_by_last_name(self, client: TestClient) -> None:
        body = client.get(BASE + "/?search=garcia").json()
        assert body["total"] == 1
        assert body["data"][0]["last_name"] == "Garcia"

    def test_search_by_city(self, client: TestClient) -> None:
        body = client.get(BASE + "/?search=tokyo").json()
        assert body["total"] == 1
        assert body["data"][0]["city"] == "Tokyo"

    def test_search_by_country(self, client: TestClient) -> None:
        body = client.get(BASE + "/?search=germany").json()
        assert body["total"] == 1
        assert body["data"][0]["country"] == "Germany"

    def test_search_no_results(self, client: TestClient) -> None:
        body = client.get(BASE + "/?search=zzznomatch").json()
        assert body["total"] == 0
        assert body["data"] == []

    def test_empty_store(self, empty_client: TestClient) -> None:
        body = empty_client.get(BASE + "/").json()
        assert body["total"] == 0
        assert body["data"] == []

    def test_invalid_skip_returns_422(self, client: TestClient) -> None:
        assert client.get(BASE + "/?skip=-1").status_code == 422

    def test_invalid_limit_zero_returns_422(self, client: TestClient) -> None:
        assert client.get(BASE + "/?limit=0").status_code == 422

    def test_limit_over_max_returns_422(self, client: TestClient) -> None:
        assert client.get(BASE + "/?limit=1001").status_code == 422


# ===========================================================================
# GET /api/v1/customers/{id}
# ===========================================================================


class TestGetCustomer:
    def test_returns_200_for_existing(self, client: TestClient) -> None:
        assert client.get(BASE + "/1").status_code == 200

    def test_all_response_fields_present(self, client: TestClient) -> None:
        body = client.get(BASE + "/1").json()
        for field in RESPONSE_FIELDS:
            assert field in body, f"Missing field: {field}"

    def test_correct_id_returned(self, client: TestClient) -> None:
        assert client.get(BASE + "/1").json()["id"] == 1

    def test_returns_404_for_missing_id(self, client: TestClient) -> None:
        assert client.get(BASE + "/9999").status_code == 404

    def test_404_detail_message(self, client: TestClient) -> None:
        body = client.get(BASE + "/9999").json()
        assert "9999" in body["detail"]

    def test_empty_store_returns_404(self, empty_client: TestClient) -> None:
        assert empty_client.get(BASE + "/1").status_code == 404


# ===========================================================================
# POST /api/v1/customers/
# ===========================================================================


class TestCreateCustomer:
    def test_returns_201(self, client: TestClient) -> None:
        assert client.post(BASE + "/", json=VALID_PAYLOAD).status_code == 201

    def test_response_contains_id(self, client: TestClient) -> None:
        body = client.post(BASE + "/", json=VALID_PAYLOAD).json()
        assert isinstance(body["id"], int)

    def test_response_matches_payload(self, client: TestClient) -> None:
        body = client.post(BASE + "/", json=VALID_PAYLOAD).json()
        for field in ("first_name", "last_name", "email", "phone", "address", "city", "country"):
            assert body[field] == VALID_PAYLOAD[field]

    def test_timestamps_present(self, client: TestClient) -> None:
        body = client.post(BASE + "/", json=VALID_PAYLOAD).json()
        assert "created_at" in body
        assert "updated_at" in body

    def test_created_record_retrievable(self, client: TestClient) -> None:
        new_id = client.post(BASE + "/", json=VALID_PAYLOAD).json()["id"]
        assert client.get(BASE + f"/{new_id}").status_code == 200

    def test_duplicate_email_returns_409(self, client: TestClient) -> None:
        payload = {**VALID_PAYLOAD, "email": "alice.johnson@example.com"}
        assert client.post(BASE + "/", json=payload).status_code == 409

    def test_missing_email_returns_422(self, client: TestClient) -> None:
        payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "email"}
        assert client.post(BASE + "/", json=payload).status_code == 422

    def test_missing_first_name_returns_422(self, client: TestClient) -> None:
        payload = {k: v for k, v in VALID_PAYLOAD.items() if k != "first_name"}
        assert client.post(BASE + "/", json=payload).status_code == 422

    def test_invalid_email_returns_422(self, client: TestClient) -> None:
        assert (
            client.post(BASE + "/", json={**VALID_PAYLOAD, "email": "not-an-email"}).status_code
            == 422
        )

    def test_invalid_phone_returns_422(self, client: TestClient) -> None:
        assert (
            client.post(
                BASE + "/",
                json={**VALID_PAYLOAD, "email": "unique@example.com", "phone": "abc"},
            ).status_code
            == 422
        )

    def test_empty_first_name_returns_422(self, client: TestClient) -> None:
        assert (
            client.post(
                BASE + "/",
                json={**VALID_PAYLOAD, "email": "u@example.com", "first_name": ""},
            ).status_code
            == 422
        )

    def test_empty_body_returns_422(self, client: TestClient) -> None:
        assert client.post(BASE + "/", json={}).status_code == 422

    def test_total_increments_after_create(self, client: TestClient) -> None:
        before = client.get(BASE + "/").json()["total"]
        client.post(BASE + "/", json=VALID_PAYLOAD)
        after = client.get(BASE + "/").json()["total"]
        assert after == before + 1


# ===========================================================================
# PATCH /api/v1/customers/{id}
# ===========================================================================


class TestUpdateCustomer:
    def test_returns_200(self, client: TestClient) -> None:
        assert client.patch(BASE + "/1", json={"city": "Updated City"}).status_code == 200

    def test_city_updated(self, client: TestClient) -> None:
        body = client.patch(BASE + "/1", json={"city": "Updated City"}).json()
        assert body["city"] == "Updated City"

    def test_unaffected_fields_unchanged(self, client: TestClient) -> None:
        original = client.get(BASE + "/1").json()
        body = client.patch(BASE + "/1", json={"city": "Somewhere"}).json()
        assert body["first_name"] == original["first_name"]
        assert body["email"] == original["email"]

    def test_update_email(self, client: TestClient) -> None:
        body = client.patch(BASE + "/1", json={"email": "new.alice@example.com"}).json()
        assert body["email"] == "new.alice@example.com"

    def test_update_phone(self, client: TestClient) -> None:
        body = client.patch(BASE + "/1", json={"phone": "+1-555-000-0001"}).json()
        assert body["phone"] == "+1-555-000-0001"

    def test_same_email_no_conflict(self, client: TestClient) -> None:
        current_email = client.get(BASE + "/1").json()["email"]
        assert client.patch(BASE + "/1", json={"email": current_email}).status_code == 200

    def test_updated_at_changes(self, client: TestClient) -> None:
        original_ts = client.get(BASE + "/1").json()["updated_at"]
        time.sleep(0.05)
        new_ts = client.patch(BASE + "/1", json={"city": "Elsewhere"}).json()["updated_at"]
        assert new_ts >= original_ts

    def test_empty_body_leaves_record_intact(self, client: TestClient) -> None:
        original = client.get(BASE + "/1").json()
        resp = client.patch(BASE + "/1", json={})
        assert resp.status_code == 200
        assert resp.json()["first_name"] == original["first_name"]
        assert resp.json()["email"] == original["email"]

    def test_nonexistent_id_returns_404(self, client: TestClient) -> None:
        assert client.patch(BASE + "/9999", json={"city": "Nowhere"}).status_code == 404

    def test_duplicate_email_returns_409(self, client: TestClient) -> None:
        assert (
            client.patch(BASE + "/1", json={"email": "bob.smith@example.com"}).status_code == 409
        )

    def test_invalid_email_returns_422(self, client: TestClient) -> None:
        assert client.patch(BASE + "/1", json={"email": "bademail"}).status_code == 422

    def test_empty_first_name_returns_422(self, client: TestClient) -> None:
        assert client.patch(BASE + "/1", json={"first_name": ""}).status_code == 422


# ===========================================================================
# DELETE /api/v1/customers/{id}
# ===========================================================================


class TestDeleteCustomer:
    def test_returns_204(self, client: TestClient) -> None:
        assert client.delete(BASE + "/1").status_code == 204

    def test_deleted_record_unreachable(self, client: TestClient) -> None:
        client.delete(BASE + "/1")
        assert client.get(BASE + "/1").status_code == 404

    def test_total_decrements_after_delete(self, client: TestClient) -> None:
        before = client.get(BASE + "/").json()["total"]
        client.delete(BASE + "/1")
        after = client.get(BASE + "/").json()["total"]
        assert after == before - 1

    def test_nonexistent_id_returns_404(self, client: TestClient) -> None:
        assert client.delete(BASE + "/9999").status_code == 404

    def test_double_delete_returns_404(self, client: TestClient) -> None:
        client.delete(BASE + "/1")
        assert client.delete(BASE + "/1").status_code == 404

    def test_delete_all_leaves_empty_list(self, client: TestClient) -> None:
        ids = [c["id"] for c in client.get(BASE + "/").json()["data"]]
        for cid in ids:
            client.delete(BASE + f"/{cid}")
        body = client.get(BASE + "/").json()
        assert body["total"] == 0
        assert body["data"] == []

    def test_empty_store_delete_returns_404(self, empty_client: TestClient) -> None:
        assert empty_client.delete(BASE + "/1").status_code == 404
