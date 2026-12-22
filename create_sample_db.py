"""Creates sample_data/shop.db, a small database for trying the app."""

import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).parent / "sample_data" / "shop.db"

TABLES = """
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    city TEXT NOT NULL
);
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    price REAL NOT NULL
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    order_date TEXT NOT NULL
);
CREATE TABLE order_items (
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
"""

CUSTOMERS = [(1, "Asha", "Chennai"), (2, "Ravi", "Mumbai"), (3, "Meera", "Chennai"), (4, "John", "Delhi")]
PRODUCTS = [(1, "Notebook", 60.0), (2, "Pen", 15.0), (3, "Backpack", 1200.0), (4, "Water bottle", 350.0)]
ORDERS = [(1, 1, "2026-11-03"), (2, 2, "2026-11-10"), (3, 1, "2026-12-01"), (4, 3, "2026-12-05")]
ORDER_ITEMS = [(1, 1, 3), (1, 2, 5), (2, 3, 1), (3, 4, 2), (4, 1, 10), (4, 3, 1)]


def create_sample_database(db_path):
    db_path.parent.mkdir(exist_ok=True)
    db_path.unlink(missing_ok=True)  # start fresh each time
    with closing(sqlite3.connect(db_path)) as connection:
        connection.executescript(TABLES)
        connection.executemany("INSERT INTO customers VALUES (?, ?, ?)", CUSTOMERS)
        connection.executemany("INSERT INTO products VALUES (?, ?, ?)", PRODUCTS)
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?)", ORDERS)
        connection.executemany("INSERT INTO order_items VALUES (?, ?, ?)", ORDER_ITEMS)
        connection.commit()


if __name__ == "__main__":
    create_sample_database(DB_PATH)
    print(f"Created {DB_PATH}")