import sqlite3
import utils
from contextlib import closing
def get_db_connection():
    """Returns a conn to the sqlite db"""
    return sqlite3.connect(utils.get_db_path())
def init_db():
    with closing(get_db_connection()) as conn:
        with conn:
            cur= conn.cursor()
            cur.execute("""
            CREATE TABLE IF NOT EXISTS diary ( id INTEGER PRIMARY KEY, title TEXT,content TEXT, date TEXT, time TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT UNIQUE, description TEXT, start_date TEXT, end_date TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS project_entries (id INTEGER PRIMARY KEY, project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE, title TEXT, content TEXT, timestamp TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, title TEXT, content TEXT, is_temp INTEGER, created_at TEXT)
            """)
            cur.execute("""
            CREATE TABLE IF NOT EXISTS list (id INTEGER PRIMARY KEY, title TEXT, items TEXT, is_temp INTEGER, created_at TEXT)
            """)
