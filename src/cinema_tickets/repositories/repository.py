import sqlite3

from ..models.movie import Movie
from ..models.hall import Hall
from ..models.show import Show
from ..models.user import User
from ..models.ticket import Ticket
from ..db_config.connection import ROOT

MODELS = dict(movies=Movie, halls=Hall, shows=Show, users=User, tickets=Ticket)


class Repository:
    def __init__(self, path=ROOT / "cinema.db"):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")

    def all(self, table):
        model = MODELS[table]
        return [model(**row) for row in self.db.execute(f"SELECT * FROM {table} ORDER BY id")]

    def get(self, table, key):
        model = MODELS[table]
        row = self.db.execute(f"SELECT * FROM {table} WHERE id=?", (key,)).fetchone()
        if row is None:
            raise ValueError("Запись с таким номером отсутствует")
        return model(**row)

    def add(self, table, **data):
        marks = ", ".join("?" for _ in data)
        fields = ", ".join(data)
        return self.db.execute(f"INSERT INTO {table} ({fields}) VALUES ({marks})",
                               tuple(data.values())).lastrowid

    def update(self, table, key, **data):
        self.get(table, key)
        fields = ", ".join(f"{name}=?" for name in data)
        self.db.execute(f"UPDATE {table} SET {fields} WHERE id=?", (*data.values(), key))

    def delete(self, table, key):
        self.get(table, key)
        self.db.execute(f"DELETE FROM {table} WHERE id=?", (key,))

    def account(self, login):
        row = self.db.execute("SELECT * FROM users WHERE login=?", (login,)).fetchone()
        return User(**row) if row else None

    def ticket_rows(self):
        return self.db.execute("""
            SELECT t.id, t.seat, t.paid, t.returned, u.login, s.id AS show_id,
                   s.starts, m.title, h.name AS hall
            FROM tickets t JOIN users u ON u.id=t.user_id
            JOIN shows s ON s.id=t.show_id JOIN movies m ON m.id=s.movie_id
            JOIN halls h ON h.id=s.hall_id ORDER BY t.id
        """)
