
import sqlite3
from pathlib import Path
from datetime import datetime

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "billing.db"


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def initialize_database():
    conn = get_connection()
    cursor = conn.cursor()

    # Company information
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            company_name TEXT NOT NULL
        )
    """)

    # Customers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT
        )
    """)

    # Products
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            price REAL NOT NULL CHECK(price >= 0)
        )
    """)

    # Invoices
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            customer_id INTEGER,
            total REAL NOT NULL,
            discount REAL DEFAULT 0,
            grand_total REAL NOT NULL,
            invoice_date TEXT NOT NULL,
            FOREIGN KEY(customer_id) REFERENCES customers(id)
        )
    """)

    # Invoice products
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoice_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY(invoice_id) REFERENCES invoices(id),
            FOREIGN KEY(product_id) REFERENCES products(id)
        )
    """)

    conn.commit()
    conn.close()

    print("Database created successfully!")
    print("All 5 tables created successfully!")


def save_company(user_name, company_name):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO users (user_name, company_name)
            VALUES (?, ?)
        """, (user_name, company_name))


def add_customer(name, phone=""):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO customers (customer_name, phone)
            VALUES (?, ?)
        """, (name, phone))

        return cursor.lastrowid


def add_product(name, price):
    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT INTO products (product_name, price)
            VALUES (?, ?)
        """, (name, price))

        return cursor.lastrowid


def get_customers():
    with get_connection() as conn:
        return conn.execute("""
            SELECT * FROM customers ORDER BY id DESC
        """).fetchall()


def get_products():
    with get_connection() as conn:
        return conn.execute("""
            SELECT * FROM products ORDER BY id DESC
        """).fetchall()


if __name__ == "__main__":
    initialize_database()
