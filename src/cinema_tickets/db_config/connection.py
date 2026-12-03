from pathlib import Path

from ..services.auth import add_user

ROOT = Path(__file__).resolve().parents[3]


def initialize(repo):
    if repo.db.execute("PRAGMA user_version").fetchone()[0]:
        return
    with repo.db:
        schema = (Path(__file__).with_name("schema.sql")).read_text(encoding="utf-8-sig")
        repo.db.executescript("BEGIN IMMEDIATE;\n" + schema)
        for name, role in [("admin", "admin"), ("cashier", "cashier"), ("viewer", "viewer")]:
            add_user(repo, name, "cinema", role)
        repo.add("tickets", show_id=1, user_id=3, seat=1, paid=350)
        repo.add("tickets", show_id=2, user_id=3, seat=2, paid=250, returned=1)
        repo.db.execute("PRAGMA user_version=1")
