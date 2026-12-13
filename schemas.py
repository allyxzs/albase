from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


UserStatus = Literal["active", "invited", "paused"]
ProductStatus = Literal["active", "draft", "archived"]
T = TypeVar("T")


class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    role: str = Field(default="member", min_length=2, max_length=40)
    status: UserStatus = "active"

    @field_validator("name", "role", mode="before")
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: EmailStr) -> str:
        return str(value).strip().lower()


class UserPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    email: EmailStr | None = None
    role: str | None = Field(default=None, min_length=2, max_length=40)
    status: UserStatus | None = None


class User(ORMModel):
    id: int
    name: str
    email: EmailStr
    role: str
    status: UserStatus
    created_at: datetime
    updated_at: datetime


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=140)
    sku: str = Field(min_length=2, max_length=48, pattern=r"^[A-Za-z0-9._/-]+$")
    category: str = Field(default="Geral", min_length=2, max_length=60)
    price: Decimal = Field(default=Decimal("0.00"), ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(default=0, ge=0, le=2_000_000_000)
    status: ProductStatus = "active"

    @field_validator("name", "sku", "category", mode="before")
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class ProductPatch(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=140)
    sku: str | None = Field(default=None, min_length=2, max_length=48, pattern=r"^[A-Za-z0-9._/-]+$")
    category: str | None = Field(default=None, min_length=2, max_length=60)
    price: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    stock: int | None = Field(default=None, ge=0, le=2_000_000_000)
    status: ProductStatus | None = None


class Product(ORMModel):
    id: int
    name: str
    sku: str
    category: str
    price: Decimal
    stock: int
    status: ProductStatus
    created_at: datetime
    updated_at: datetime


class Page(BaseModel, Generic[T]):
    data: list[T]
    total: int
    limit: int
    offset: int
    has_more: bool


class ErrorBody(BaseModel):
    code: str
    message: str
    fields: list[dict[str, str]] | None = None


class ErrorResponse(BaseModel):
    error: ErrorBody
