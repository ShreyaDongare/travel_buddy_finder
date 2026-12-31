"""MySQL connection + a tiny query helper."""
import mysql.connector
from mysql.connector import Error

from backend.config import Config


def get_connection():
    """Return an open MySQL connection, or None if it fails."""
    try:
        conn = mysql.connector.connect(**Config.DB)
        return conn if conn.is_connected() else None
    except Error as e:
        print(f"DB connection error: {e}")
        return None


def q(conn, sql, args=None, one=False, commit=False):
    """
    Run a parameterised query.
      - SELECT  -> list of dicts (or a single dict when one=True)
      - commit=True -> commits and returns lastrowid
    """
    cur = conn.cursor(dictionary=True)
    try:
        cur.execute(sql, args) if args is not None else cur.execute(sql)
        if commit:
            conn.commit()
            return cur.lastrowid
        return cur.fetchone() if one else cur.fetchall()
    except Error as e:
        print(f"Query error: {e}\n  SQL : {sql}\n  Args: {args}")
        raise
    finally:
        cur.close()
