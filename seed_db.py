import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "erp.db")


def seed():
    conn = sqlite3.connect(DB_PATH)
    conn.executescript("""
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS stock;
    DROP TABLE IF EXISTS sales_orders;
    DROP TABLE IF EXISTS tickets;

    CREATE TABLE customers (customer_id TEXT PRIMARY KEY, name TEXT,
                            credit_limit REAL, credit_used REAL);
    CREATE TABLE stock (material_id TEXT, plant TEXT, quantity REAL);
    CREATE TABLE sales_orders (so_id TEXT PRIMARY KEY, customer_id TEXT,
                               material_id TEXT, plant TEXT, qty REAL,
                               value REAL, status TEXT);
    CREATE TABLE tickets (ticket_id TEXT PRIMARY KEY, title TEXT,
                          reporter TEXT, status TEXT);
    """)
    conn.executemany("INSERT INTO customers VALUES (?,?,?,?)", [
        ("C-100", "FreshMart Retail", 500000, 480000),
        ("C-200", "GlowCare Pharmacies", 800000, 120000),
    ])
    conn.executemany("INSERT INTO stock VALUES (?,?,?)", [
        ("MAT-1001", "P1000", 40),
        ("MAT-1001", "P2000", 900),
        ("MAT-1002", "P1000", 1500),
    ])
    conn.executemany("INSERT INTO sales_orders VALUES (?,?,?,?,?,?,?)", [
        ("SO-5001", "C-200", "MAT-1001", "P1000", 500, 125000, "Delivery not created"),
        ("SO-5002", "C-100", "MAT-1002", "P1000", 300, 60000, "Credit block"),
    ])
    conn.executemany("INSERT INTO tickets VALUES (?,?,?,?)", [
        ("TCK-001", "Delivery not getting created for SO-5001", "Priya", "Open"),
        ("TCK-002", "Sales order SO-5002 blocked", "Rahul", "Open"),
    ])
    conn.commit()
    conn.close()
    print("Database created:", DB_PATH)


if __name__ == "__main__":
    seed()
