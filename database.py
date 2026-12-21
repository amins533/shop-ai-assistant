
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("shop.db")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL CHECK(price >= 0)
            )
        """)

        # Beispieldaten nur beim ersten Start einfügen
        count = connection.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        if count == 0:
            connection.executemany(
                "INSERT INTO products (name, price) VALUES (?, ?)",
                [
                    ("Smartphone", 549.99),
                    ("Laptop", 999.99),
                    ("Monitor", 249.99)
                ]
            )

        connection.commit()

    finally:
        connection.close()


if __name__ == "__main__":
    init_db()

    connection = get_connection()

    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    for product in products:
        print(dict(product))

    connection.close()
