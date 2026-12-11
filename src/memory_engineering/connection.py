import sqlite3

from dotenv import load_dotenv

load_dotenv()

DB = "memory.db"


def create_connection():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    return conn, cursor
