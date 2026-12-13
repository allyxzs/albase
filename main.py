from __future__ import annotations

import sqlite3
import os
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from database import connect, initialize, session
from schemas import (
    ErrorResponse,
    Page,
    Product,
    ProductCreate,
    ProductPatch,
    ProductStatus,
    User,
    UserCreate,
    UserPatch,
    UserStatus,
)


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
ALLOWED_USER_SORTS = {"name": "name COLLATE NOCASE", "newest": "created_at DESC", "oldest": "created_at ASC"}
ALLOWED_PRODUCT_SORTS = {
    "newest": "created_at DESC", "oldest": "created_at ASC", "name": "name COLLATE NOCASE",
    "price_low": "price_cents ASC", "price_high": "price_cents DESC", "stock_low": "stock ASC",
}


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize()
    yield


app = FastAPI(
    title="AlBase API",
    summary="Uma base clara para os dados do seu produto.",
    description=(
        "API REST para cadastrar e administrar usuários e produtos. "
        "As rotas ficam em `/api/v1`; use os schemas para conhecer cada campo. "
        "O painel do AlBase consome esta mesma API."
    ),
    version="1.0.0",
    contact={"name": "AlBase", "url": "https://github.com/allyxzs/albase"},
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Sistema", "description": "Estado do serviço e resumo dos registros."},
        {"name": "Usuários", "description": "Criação, consulta, edição e remoção de usuários."},
        {"name": "Produtos", "description": "Catálogo, preços e estoque."},
    ],
)
app.mount("/static", StaticFiles(directory=STATIC), name="static")
cors_origins = [origin.strip() for origin in os.getenv("ALBASE_CORS_ORIGINS", "").split(",") if origin.strip()]
if cors_origins:
    app.add_middleware(CORSMiddleware, allow_origins=cors_origins, allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type", "Authorization"])


def get_db():
    db = connect()
    try:
        yield db
    finally:
        db.close()


DB = Annotated[sqlite3.Connection, Depends(get_db)]


def error(code: str, message: str, status_code: int, fields: list[dict[str, str]] | None = None):
    return JSONResponse(status_code=status_code, content={"error": {"code": code, "message": message, "fields": fields}})


@app.exception_handler(RequestValidationError)
async def validation_error(_: Request, exc: RequestValidationError):
    fields = [{"field": ".".join(str(part) for part in e["loc"] if part != "body"), "message": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"error": {"code": "VALIDATION_ERROR", "message": "Confira os campos destacados e tente novamente.", "fields": fields}})


def conflict_for(exc: sqlite3.IntegrityError, kind: str) -> HTTPException:
    message = str(exc).lower()
    if "email" in message:
        return HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    if "sku" in message:
        return HTTPException(status_code=409, detail="Este SKU já está cadastrado.")
    return HTTPException(status_code=422, detail="Os dados informados não atendem às regras da base.")


@app.exception_handler(HTTPException)
async def http_error(_: Request, exc: HTTPException):
    codes = {404: "NOT_FOUND", 409: "CONFLICT", 422: "INVALID_RECORD"}
    return JSONResponse(status_code=exc.status_code, content={"error": {"code": codes.get(exc.status_code, "REQUEST_ERROR"), "message": str(exc.detail), "fields": None}})


def user_out(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def product_out(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"], "name": row["name"], "sku": row["sku"], "category": row["category"],
        "price": f"{row['price_cents'] // 100}.{row['price_cents'] % 100:02d}", "stock": row["stock"],
        "status": row["status"], "created_at": row["created_at"], "updated_at": row["updated_at"],
    }


def page_rows(db: sqlite3.Connection, table: str, select: str, where: str, params: list[Any], limit: int, offset: int, order: str, mapper):
    total = db.execute(f"SELECT count(*) FROM {table} {where}", params).fetchone()[0]
    rows = db.execute(f"SELECT {select} FROM {table} {where} ORDER BY {order} LIMIT ? OFFSET ?", [*params, limit, offset]).fetchall()
    return {"data": [mapper(row) for row in rows], "total": total, "limit": limit, "offset": offset, "has_more": offset + len(rows) < total}


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/api/v1/health", tags=["Sistema"], summary="Verifica se a API está disponível")
def health(db: DB):
    db.execute("SELECT 1")
    return {"status": "ok", "service": "AlBase API", "version": app.version}


@app.get("/api/v1/overview", tags=["Sistema"], summary="Resumo da base para o painel")
def overview(db: DB):
    users = db.execute("SELECT count(*) AS total, sum(status = 'active') AS active, sum(status = 'invited') AS invited FROM users").fetchone()
    products = db.execute("SELECT count(*) AS total, sum(stock) AS units, sum(stock <= 5 AND status = 'active') AS low_stock, sum(status = 'draft') AS drafts FROM products").fetchone()
    latest = db.execute("SELECT id, name, 'user' AS kind, created_at FROM users UNION ALL SELECT id, name, 'product' AS kind, created_at FROM products ORDER BY created_at DESC LIMIT 5").fetchall()
    by_category = db.execute("SELECT category, count(*) AS count FROM products GROUP BY category ORDER BY count DESC, category LIMIT 6").fetchall()
    return {
        "users": {"total": users["total"], "active": users["active"] or 0, "invited": users["invited"] or 0},
        "products": {"total": products["total"], "units": products["units"] or 0, "low_stock": products["low_stock"] or 0, "drafts": products["drafts"] or 0},
        "recent": [dict(row) for row in latest], "categories": [dict(row) for row in by_category],
    }


@app.get("/api/v1/export", tags=["Sistema"], summary="Exporta todos os registros em JSON")
def export_records(db: DB):
    users = db.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
    products = db.execute("SELECT * FROM products ORDER BY id ASC").fetchall()
    return {"application": "AlBase", "version": 1, "users": [user_out(row) for row in users], "products": [product_out(row) for row in products]}


@app.get("/api/v1/users", response_model=Page[User], tags=["Usuários"], summary="Lista e pesquisa usuários")
def list_users(
    db: DB,
    q: str | None = Query(default=None, max_length=120, description="Busca por nome, e-mail ou função"),
    status_filter: UserStatus | None = Query(default=None, alias="status"),
    sort: Literal["newest", "oldest", "name"] = "newest",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    clauses: list[str] = []; params: list[Any] = []
    if q and q.strip():
        clauses.append("(name LIKE ? OR email LIKE ? OR role LIKE ?)")
        term = f"%{q.strip()}%"; params.extend([term, term, term])
    if status_filter:
        clauses.append("status = ?"); params.append(status_filter)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return page_rows(db, "users", "*", where, params, limit, offset, ALLOWED_USER_SORTS[sort], user_out)


@app.post("/api/v1/users", response_model=User, status_code=201, tags=["Usuários"], summary="Cadastra um usuário")
def create_user(body: UserCreate, db: DB):
    try:
        with session() as tx:
            cursor = tx.execute("INSERT INTO users (name,email,role,status) VALUES (?,?,?,?)", (body.name, str(body.email).lower(), body.role, body.status))
            row = tx.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return user_out(row)
    except sqlite3.IntegrityError as exc:
        raise conflict_for(exc, "user")


@app.get("/api/v1/users/{user_id}", response_model=User, tags=["Usuários"], summary="Consulta um usuário")
def get_user(user_id: int, db: DB):
    row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None: raise HTTPException(404, "Usuário não encontrado.")
    return user_out(row)


@app.patch("/api/v1/users/{user_id}", response_model=User, tags=["Usuários"], summary="Atualiza parte dos dados de um usuário")
def patch_user(user_id: int, body: UserPatch, db: DB):
    updates = body.model_dump(exclude_unset=True)
    if not updates: raise HTTPException(422, "Envie pelo menos um campo para atualizar.")
    if any(value is None for value in updates.values()): raise HTTPException(422, "Os campos enviados não podem ser nulos.")
    if "email" in updates: updates["email"] = str(updates["email"]).lower()
    if "name" in updates: updates["name"] = updates["name"].strip()
    if "role" in updates: updates["role"] = updates["role"].strip()
    try:
        with session() as tx:
            if tx.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone() is None: raise HTTPException(404, "Usuário não encontrado.")
            updates["updated_at"] = "strftime('%Y-%m-%dT%H:%M:%fZ','now')"
            setters = [f"{key} = {value}" if key == "updated_at" else f"{key} = ?" for key, value in updates.items()]
            values = [v for k, v in updates.items() if k != "updated_at"]
            tx.execute(f"UPDATE users SET {', '.join(setters)} WHERE id = ?", [*values, user_id])
            row = tx.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return user_out(row)
    except sqlite3.IntegrityError as exc:
        raise conflict_for(exc, "user")


@app.delete("/api/v1/users/{user_id}", status_code=204, tags=["Usuários"], summary="Exclui um usuário")
def delete_user(user_id: int, db: DB):
    with session() as tx:
        cursor = tx.execute("DELETE FROM users WHERE id = ?", (user_id,))
        if cursor.rowcount == 0: raise HTTPException(404, "Usuário não encontrado.")
    return Response(status_code=204)


@app.get("/api/v1/products", response_model=Page[Product], tags=["Produtos"], summary="Lista e pesquisa produtos")
def list_products(
    db: DB,
    q: str | None = Query(default=None, max_length=140, description="Busca por nome, SKU ou categoria"),
    category: str | None = Query(default=None, max_length=60),
    status_filter: ProductStatus | None = Query(default=None, alias="status"),
    low_stock: bool = False,
    sort: Literal["newest", "oldest", "name", "price_low", "price_high", "stock_low"] = "newest",
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    clauses: list[str] = []; params: list[Any] = []
    if q and q.strip():
        clauses.append("(name LIKE ? OR sku LIKE ? OR category LIKE ?)")
        term = f"%{q.strip()}%"; params.extend([term, term, term])
    if category: clauses.append("category = ? COLLATE NOCASE"); params.append(category.strip())
    if status_filter: clauses.append("status = ?"); params.append(status_filter)
    if low_stock: clauses.append("stock <= 5 AND status = 'active'")
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    return page_rows(db, "products", "*", where, params, limit, offset, ALLOWED_PRODUCT_SORTS[sort], product_out)


@app.post("/api/v1/products", response_model=Product, status_code=201, tags=["Produtos"], summary="Cadastra um produto")
def create_product(body: ProductCreate, db: DB):
    cents = int(body.price * 100)
    try:
        with session() as tx:
            cursor = tx.execute("INSERT INTO products (name,sku,category,price_cents,stock,status) VALUES (?,?,?,?,?,?)", (body.name, body.sku, body.category, cents, body.stock, body.status))
            row = tx.execute("SELECT * FROM products WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return product_out(row)
    except sqlite3.IntegrityError as exc:
        raise conflict_for(exc, "product")


@app.get("/api/v1/products/{product_id}", response_model=Product, tags=["Produtos"], summary="Consulta um produto")
def get_product(product_id: int, db: DB):
    row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    if row is None: raise HTTPException(404, "Produto não encontrado.")
    return product_out(row)


@app.patch("/api/v1/products/{product_id}", response_model=Product, tags=["Produtos"], summary="Atualiza parte dos dados de um produto")
def patch_product(product_id: int, body: ProductPatch, db: DB):
    updates = body.model_dump(exclude_unset=True)
    if not updates: raise HTTPException(422, "Envie pelo menos um campo para atualizar.")
    if any(value is None for value in updates.values()): raise HTTPException(422, "Os campos enviados não podem ser nulos.")
    for key in ("name", "sku", "category"):
        if key in updates: updates[key] = updates[key].strip()
    if "price" in updates: updates["price_cents"] = int(updates.pop("price") * 100)
    try:
        with session() as tx:
            if tx.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone() is None: raise HTTPException(404, "Produto não encontrado.")
            updates["updated_at"] = "strftime('%Y-%m-%dT%H:%M:%fZ','now')"
            setters = [f"{key} = {value}" if key == "updated_at" else f"{key} = ?" for key, value in updates.items()]
            values = [v for k, v in updates.items() if k != "updated_at"]
            tx.execute(f"UPDATE products SET {', '.join(setters)} WHERE id = ?", [*values, product_id])
            row = tx.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return product_out(row)
    except sqlite3.IntegrityError as exc:
        raise conflict_for(exc, "product")


@app.delete("/api/v1/products/{product_id}", status_code=204, tags=["Produtos"], summary="Exclui um produto")
def delete_product(product_id: int, db: DB):
    with session() as tx:
        cursor = tx.execute("DELETE FROM products WHERE id = ?", (product_id,))
        if cursor.rowcount == 0: raise HTTPException(404, "Produto não encontrado.")
    return Response(status_code=204)

