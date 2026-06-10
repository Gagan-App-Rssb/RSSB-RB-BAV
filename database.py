"""
database.py — SQLite database initialization and helpers
All tables are created automatically on first run.
"""

import sqlite3
import os
import hashlib
import bcrypt
from datetime import datetime

DB_PATH = "inventory.db"


# ─────────────────────────────────────────────
# Connection helper
# ─────────────────────────────────────────────
def get_connection():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


# ─────────────────────────────────────────────
# Schema creation
# ─────────────────────────────────────────────
def init_db():
    conn = get_connection()
    c = conn.cursor()

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT UNIQUE NOT NULL,
            full_name   TEXT,
            email       TEXT,
            password    TEXT NOT NULL,
            role        TEXT NOT NULL DEFAULT 'user',
            status      TEXT NOT NULL DEFAULT 'active',
            created_at  TEXT DEFAULT (datetime('now'))
        )
    """)

    # Materials table
    c.execute("""
        CREATE TABLE IF NOT EXISTS materials (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            material_code   TEXT UNIQUE NOT NULL,
            material_name   TEXT NOT NULL,
            category        TEXT,
            unit            TEXT,
            opening_stock   REAL DEFAULT 0,
            purchase_price  REAL DEFAULT 0,
            selling_price   REAL DEFAULT 0,
            reorder_level   REAL DEFAULT 0,
            is_active       INTEGER DEFAULT 1,
            created_at      TEXT DEFAULT (datetime('now')),
            updated_at      TEXT DEFAULT (datetime('now'))
        )
    """)

    # Transactions table
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            txn_date        TEXT NOT NULL,
            material_id     INTEGER NOT NULL,
            txn_type        TEXT NOT NULL,
            quantity        REAL NOT NULL,
            unit_price      REAL DEFAULT 0,
            total_amount    REAL DEFAULT 0,
            remarks         TEXT,
            created_by      TEXT,
            created_at      TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (material_id) REFERENCES materials(id)
        )
    """)

    # Audit logs table
    c.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            log_time    TEXT DEFAULT (datetime('now')),
            username    TEXT,
            action      TEXT,
            details     TEXT
        )
    """)

    conn.commit()

    # Seed default admin user if no users exist
    c.execute("SELECT COUNT(*) as cnt FROM users")
    if c.fetchone()["cnt"] == 0:
        hashed = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()
        c.execute("""
            INSERT INTO users (username, full_name, email, password, role, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("admin", "System Admin", "admin@company.com", hashed, "admin", "active"))
        conn.commit()

    conn.close()


# ─────────────────────────────────────────────
# Auth helpers
# ─────────────────────────────────────────────
def verify_user(username: str, password: str):
    """Return user row if credentials valid, else None."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND status='active'", (username,))
    row = c.fetchone()
    conn.close()
    if row and bcrypt.checkpw(password.encode(), row["password"].encode()):
        return dict(row)
    return None


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


# ─────────────────────────────────────────────
# Audit log helper
# ─────────────────────────────────────────────
def log_action(username: str, action: str, details: str = ""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO audit_logs (username, action, details) VALUES (?,?,?)",
        (username, action, details)
    )
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
# Material helpers
# ─────────────────────────────────────────────
def get_all_materials(active_only=False):
    conn = get_connection()
    q = "SELECT * FROM materials"
    if active_only:
        q += " WHERE is_active=1"
    q += " ORDER BY material_code"
    import pandas as pd
    df = pd.read_sql_query(q, conn)
    conn.close()
    return df


def get_material_by_code(code: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM materials WHERE material_code=?", (code,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def upsert_material(data: dict, username: str = "system"):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT id FROM materials WHERE material_code=?", (data["material_code"],))
    existing = c.fetchone()
    if existing:
        c.execute("""
            UPDATE materials SET
                material_name=?, category=?, unit=?, opening_stock=?,
                purchase_price=?, selling_price=?, reorder_level=?,
                is_active=?, updated_at=datetime('now')
            WHERE material_code=?
        """, (
            data["material_name"], data.get("category",""), data.get("unit",""),
            float(data.get("opening_stock",0)), float(data.get("purchase_price",0)),
            float(data.get("selling_price",0)), float(data.get("reorder_level",0)),
            int(data.get("is_active",1)), data["material_code"]
        ))
        action = "Material Updated"
    else:
        c.execute("""
            INSERT INTO materials
                (material_code, material_name, category, unit, opening_stock,
                 purchase_price, selling_price, reorder_level, is_active)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (
            data["material_code"], data["material_name"],
            data.get("category",""), data.get("unit",""),
            float(data.get("opening_stock",0)), float(data.get("purchase_price",0)),
            float(data.get("selling_price",0)), float(data.get("reorder_level",0)),
            int(data.get("is_active",1))
        ))
        action = "Material Created"
    conn.commit()
    conn.close()
    log_action(username, action, f"Material Code: {data['material_code']}")


def delete_material(material_id: int, username: str):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT material_code FROM materials WHERE id=?", (material_id,))
    row = c.fetchone()
    conn.execute("DELETE FROM materials WHERE id=?", (material_id,))
    conn.commit()
    conn.close()
    if row:
        log_action(username, "Material Deleted", f"ID: {material_id}, Code: {row['material_code']}")


# ─────────────────────────────────────────────
# Transaction helpers
# ─────────────────────────────────────────────
def get_all_transactions():
    conn = get_connection()
    import pandas as pd
    df = pd.read_sql_query("""
        SELECT t.id, t.txn_date, m.material_code, m.material_name,
               t.txn_type, t.quantity, t.unit_price, t.total_amount,
               t.remarks, t.created_by, t.created_at, t.material_id
        FROM transactions t
        JOIN materials m ON t.material_id = m.id
        ORDER BY t.txn_date DESC, t.id DESC
    """, conn)
    conn.close()
    return df


def add_transaction(data: dict, username: str):
    conn = get_connection()
    total = float(data.get("quantity", 0)) * float(data.get("unit_price", 0))
    conn.execute("""
        INSERT INTO transactions
            (txn_date, material_id, txn_type, quantity, unit_price, total_amount, remarks, created_by)
        VALUES (?,?,?,?,?,?,?,?)
    """, (
        data["txn_date"], data["material_id"], data["txn_type"],
        float(data["quantity"]), float(data.get("unit_price", 0)),
        total, data.get("remarks", ""), username
    ))
    conn.commit()
    conn.close()
    log_action(username, "Transaction Added",
               f"Type:{data['txn_type']} Qty:{data['quantity']} Material ID:{data['material_id']}")


def delete_transaction(txn_id: int, username: str):
    conn = get_connection()
    conn.execute("DELETE FROM transactions WHERE id=?", (txn_id,))
    conn.commit()
    conn.close()
    log_action(username, "Transaction Deleted", f"Txn ID: {txn_id}")


# ─────────────────────────────────────────────
# Stock ledger computation
# ─────────────────────────────────────────────
def get_stock_ledger():
    conn = get_connection()
    import pandas as pd

    materials_df = pd.read_sql_query(
        "SELECT id, material_code, material_name, opening_stock, purchase_price, selling_price, reorder_level "
        "FROM materials WHERE is_active=1", conn
    )
    txn_df = pd.read_sql_query(
        "SELECT material_id, txn_type, quantity FROM transactions", conn
    )
    conn.close()

    if materials_df.empty:
        return pd.DataFrame()

    def calc_stock(mid, opening):
        sub = txn_df[txn_df["material_id"] == mid]
        purchases   = sub[sub["txn_type"] == "Purchase"]["quantity"].sum()
        sales       = sub[sub["txn_type"] == "Sale"]["quantity"].sum()
        adjustments = sub[sub["txn_type"] == "Adjustment"]["quantity"].sum()
        return opening + purchases - sales + adjustments

    materials_df["current_stock"] = materials_df.apply(
        lambda r: calc_stock(r["id"], r["opening_stock"]), axis=1
    )
    materials_df["stock_value"] = materials_df["current_stock"] * materials_df["purchase_price"]
    materials_df["low_stock"]   = materials_df["current_stock"] <= materials_df["reorder_level"]
    return materials_df


# ─────────────────────────────────────────────
# User management helpers
# ─────────────────────────────────────────────
def get_all_users():
    conn = get_connection()
    import pandas as pd
    df = pd.read_sql_query(
        "SELECT id, username, full_name, email, role, status, created_at FROM users ORDER BY id",
        conn
    )
    conn.close()
    return df


def create_user(data: dict, admin_user: str):
    conn = get_connection()
    hashed = hash_password(data["password"])
    conn.execute("""
        INSERT INTO users (username, full_name, email, password, role, status)
        VALUES (?,?,?,?,?,?)
    """, (data["username"], data.get("full_name",""), data.get("email",""),
          hashed, data.get("role","user"), data.get("status","active")))
    conn.commit()
    conn.close()
    log_action(admin_user, "User Created", f"Username: {data['username']}")


def update_user(user_id: int, data: dict, admin_user: str):
    conn = get_connection()
    conn.execute("""
        UPDATE users SET full_name=?, email=?, role=?, status=? WHERE id=?
    """, (data.get("full_name",""), data.get("email",""),
          data.get("role","user"), data.get("status","active"), user_id))
    conn.commit()
    conn.close()
    log_action(admin_user, "User Updated", f"User ID: {user_id}")


def reset_user_password(user_id: int, new_password: str, admin_user: str):
    conn = get_connection()
    hashed = hash_password(new_password)
    conn.execute("UPDATE users SET password=? WHERE id=?", (hashed, user_id))
    conn.commit()
    conn.close()
    log_action(admin_user, "Password Reset", f"User ID: {user_id}")


def get_audit_logs():
    conn = get_connection()
    import pandas as pd
    df = pd.read_sql_query(
        "SELECT * FROM audit_logs ORDER BY id DESC LIMIT 1000", conn
    )
    conn.close()
    return df
