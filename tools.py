import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "erp.db")


def _query(sql, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return rows


def get_sales_order(so_id):
    rows = _query("SELECT * FROM sales_orders WHERE so_id = ?", (so_id,))
    return rows[0] if rows else None


def get_customer(customer_id):
    rows = _query("SELECT * FROM customers WHERE customer_id = ?", (customer_id,))
    return rows[0] if rows else None


def get_stock(material_id):
    return _query("SELECT * FROM stock WHERE material_id = ?", (material_id,))


def get_tickets():
    return _query("SELECT * FROM tickets")
