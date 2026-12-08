import sqlite3
from typing import Optional, List, Dict, Union

class DatabaseRepository:
    def __init__(self, db_path: str = ':memory:'):
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row 
        self._create_table()

    def _create_table(self):
        with self.conn:
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    message TEXT NOT NULL
                )
            ''')

    def _validate_data(self, comment_id: int, username: str, message: str) -> bool:
        """Вспомогательный метод для валидации"""
        if not isinstance(comment_id, int):
            raise TypeError("ID должен быть целым числом")
        if not isinstance(username, str) or not isinstance(message, str):
            raise TypeError("Имя и сообщение должны быть строками")
        if len(username) > 256:
            raise ValueError("Имя не должно превышать 256 символов")
        if len(message) > 8096:
            raise ValueError("Сообщение не должно превышать 8096 символов")
        return True

    def get_by_id(self, comment_id: int) -> Optional[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, message FROM comments WHERE id = ?", (comment_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_by_name(self, username: str) -> List[Dict]:
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, message FROM comments WHERE name = ?", (username,))
        return [dict(row) for row in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        try:
            self._validate_data(comment_id, username, message)
            with self.conn:
                self.conn.execute(
                    "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                    (comment_id, username, message)
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def update(self, comment_id: int, new_message: str) -> bool:
        try:
            if not isinstance(new_message, str):
                raise TypeError("Сообщение должно быть строкой")
            if len(new_message) > 8096:
                raise ValueError("Сообщение не должно превышать 8096 символов")
                
            with self.conn:
                cursor = self.conn.execute(
                    "UPDATE comments SET message = ? WHERE id = ?",
                    (new_message, comment_id)
                )
            return cursor.rowcount > 0
        except Exception:
            return False

    def delete(self, comment_id: int) -> bool:
        with self.conn:
            cursor = self.conn.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        return cursor.rowcount > 0

    def close(self):
        self.conn.close()