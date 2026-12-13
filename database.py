"""Small, explicit SQLite layer for AlBase."""
from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


ROOT = Path(__file__).resolve().parent
DEFAULT_DB = ROOT / "data" / "albase.db"


def database_path() -> Path:
    return Path(os.getenv("ALBASE_DB_PATH", str(DEFAULT_DB))).expanduser().resolve()


def connect() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path, timeout=10, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA busy_timeout = 10000")
    return db


def initialize() -> None:
    db = connect()
    try:
        db.execute("PRAGMA journal_mode = WAL")
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 2 AND 120),
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                role TEXT NOT NULL DEFAULT 'member' CHECK(length(role) BETWEEN 2 AND 40),
                status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','invited','paused')),
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
            );
            CREATE INDEX IF NOT EXISTS users_name_idx ON users(name COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS users_created_idx ON users(created_at DESC);

            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL CHECK(length(trim(name)) BETWEEN 2 AND 140),
                sku TEXT NOT NULL COLLATE NOCASE UNIQUE,
                category TEXT NOT NULL DEFAULT 'Geral' CHECK(length(category) BETWEEN 2 AND 60),
                price_cents INTEGER NOT NULL DEFAULT 0 CHECK(price_cents >= 0),
                stock INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),
                status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active','draft','archived')),
                created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
                updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now'))
            );
            CREATE INDEX IF NOT EXISTS products_name_idx ON products(name COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS products_category_idx ON products(category COLLATE NOCASE);
            CREATE INDEX IF NOT EXISTS products_created_idx ON products(created_at DESC);
            CREATE INDEX IF NOT EXISTS products_stock_idx ON products(stock);
            """
        )
    finally:
        db.close()


@contextmanager
def session() -> Iterator[sqlite3.Connection]:
    db = connect()
    try:
        db.execute("BEGIN")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
