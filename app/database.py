from pathlib import Path
import sqlite3
from .paths import DB_PATH


class DataStore:
    def __init__(self):
        if not Path(DB_PATH).is_file():
            self.create_table()

    def _create_connection(self):
        return sqlite3.connect(DB_PATH)

    def create_table(self):
        with self._create_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS data (
                    id INTEGER PRIMARY KEY,
                    query TEXT,
                    selected TEXT,
                    selectedRank INTEGER,
                    anno TEXT,
                    datetime TEXT
                )
            ''')
            conn.commit()

    def store_data(self, data):
        with self._create_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO data (query, selected, selectedRank, anno, datetime)
                VALUES (?, ?, ?, ?, ?)
            ''', (data.get('query'), data.get('selected'), data.get('selectedRank'), data.get('anno'), data.get('datetime')))
            conn.commit()

    def get_all_data(self):
        with self._create_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM data')
            data = cursor.fetchall()
        return data
