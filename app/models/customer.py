"""Pydantic schemas for the Customer resource.

Schemas follow the pattern:
  CustomerBase      – shared fields
  CustomerCreate    – request body for POST
  CustomerUpdate    – request body for PATCH (all fields optional)
  CustomerResponse  – API response representation
  CustomerListResponse – paginated list wrapper
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class CustomerBase(BaseModel):
    """Shared customer fields used across all schemas."""

    first_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Customer's first name",
        examples=["Alice"],
    )
    last_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Customer's last name",
        examples=["Johnson"],
    )
    email: EmailStr = Field(
        ...,
        description="Unique customer email address",
        examples=["alice.johnson@example.com"],
    )
    phone: str = Field(
        ...,
        pattern=r"^\+?[\d\s\-()\[\]]{7,20}$",
        description="Phone number (7–20 digits; optional leading +)",
        examples=["+1-202-555-0101"],
    )
    address: str = Field(
        ...,
        min_length=1,
        max_length=250,
        description="Street address",
        examples=["100 Main St"],
    )
    city: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="City",
        examples=["New York"],
    )
    country: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Country",
        examples=["United States"],
    )


class CustomerCreate(CustomerBase):
    """Request body for creating a new customer."""


class CustomerUpdate(BaseModel):
    """Request body for partially updating an existing customer.

    Every field is optional; only supplied fields are modified.
    """

    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, pattern=r"^\+?[\d\s\-()\[\]]{7,20}$")
    address: Optional[str] = Field(None, min_length=1, max_length=250)
    city: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=2, max_length=100)


class CustomerResponse(CustomerBase):
    """Customer representation returned by the API."""

    id: int = Field(..., description="Auto-assigned unique identifier", examples=[1])
    created_at: datetime = Field(..., description="UTC timestamp of record creation")
    updated_at: datetime = Field(..., description="UTC timestamp of last update")

    model_config = {"from_attributes": True}


class CustomerListResponse(BaseModel):
    """Paginated list response for the GET /customers/ endpoint."""

    total: int = Field(..., description="Total records matching the query")
    skip: int = Field(..., description="Number of records skipped")
    limit: int = Field(..., description="Maximum records returned in this page")
    data: list[CustomerResponse] = Field(..., description="Page of customer records")
