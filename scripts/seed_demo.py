"""Add a small fictional dataset to an empty or existing AlBase database."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from database import connect, initialize  # noqa: E402


USERS = [
    ("Marina Costa", "marina@atelier.example", "Owner", "active"),
    ("João Martins", "joao@atelier.example", "Product designer", "active"),
    ("Nina Carvalho", "nina@atelier.example", "Operations", "active"),
    ("Rafa Lima", "rafa@atelier.example", "Developer", "invited"),
    ("Bia Nunes", "bia@atelier.example", "Community", "paused"),
]
PRODUCTS = [
    ("Caderno Aurora", "AUR-001", "Papelaria", 4890, 42, "active"),
    ("Caneca de Barro", "BAR-014", "Casa", 7200, 4, "active"),
    ("Bolsa de Linho", "LIN-023", "Acessórios", 12800, 16, "active"),
    ("Kit de Carimbos", "CAR-008", "Papelaria", 3950, 0, "draft"),
    ("Vaso Horizonte", "VAS-031", "Casa", 9600, 7, "active"),
]


def main() -> None:
    initialize()
    db = connect()
    try:
        db.executemany("INSERT OR IGNORE INTO users (name,email,role,status) VALUES (?,?,?,?)", USERS)
        db.executemany("INSERT OR IGNORE INTO products (name,sku,category,price_cents,stock,status) VALUES (?,?,?,?,?,?)", PRODUCTS)
        print(f"AlBase demo pronta: {db.execute('SELECT count(*) FROM users').fetchone()[0]} usuários, {db.execute('SELECT count(*) FROM products').fetchone()[0]} produtos.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
