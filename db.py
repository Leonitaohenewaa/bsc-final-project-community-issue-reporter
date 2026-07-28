import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "issues.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "schema.sql")


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    try:
        with open(SCHEMA_PATH, "r") as file:
            conn.executescript(file.read())
        conn.commit()
    finally:
        conn.close()


def query_db(query, args=(), one=False):
    conn = get_connection()
    try:
        rows = conn.execute(query, args).fetchall()
        results = [dict(row) for row in rows]
        return (results[0] if results else None) if one else results
    finally:
        conn.close()


def execute_db(query, args=()):
    conn = get_connection()
    try:
        cursor = conn.execute(query, args)
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()
