import mysql.connector
from backend.config import Config

env_file = Config.FRONTEND_DIR.parent / ".env"
print("Looking for .env at:", env_file, "| found:", env_file.exists())
print("Using:", {**Config.DB, "password": "(set)" if Config.DB["password"] else "(EMPTY)"})

try:
    conn = mysql.connector.connect(**Config.DB)
    print("Connected! MySQL version:", conn.get_server_info())
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    print("Tables found:", len(cur.fetchall()), "(should be 13)")
except mysql.connector.Error as e:
    print("FAILED -> error", e.errno, ":", e.msg)