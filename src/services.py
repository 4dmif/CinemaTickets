import hashlib
import hmac
import secrets
from datetime import datetime

from repository import ROOT


def digest(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 120000).hex()


def add_user(repo, login, password, role="viewer"):
    login = login.strip()
    if not login or not password.strip():
        raise ValueError("Введите логин и пароль")
    if repo.account(login):
        raise ValueError("Логин уже занят")
    salt = secrets.token_hex(16)
    return repo.add("users", login=login, role=role, password_hash=salt + ":" + digest(password, salt))


def authenticate(repo, login, password):
    user = repo.account(login.strip())
    if user:
        salt, expected = user.password_hash.split(":")
        if hmac.compare_digest(digest(password, salt), expected):
            return user
    raise ValueError("Неверный логин или пароль")


def find_buyer(repo, login):
    user = repo.account(login.strip())
    if user is None:
        raise ValueError("Покупатель не найден")
    return user


def initialize(repo):
    if repo.db.execute("PRAGMA user_version").fetchone()[0]:
        return
    with repo.db:
        schema = (ROOT / "src/schema.sql").read_text(encoding="utf-8-sig")
        repo.db.executescript("BEGIN IMMEDIATE;\n" + schema)
        for name, role in [("admin", "admin"), ("cashier", "cashier"), ("viewer", "viewer")]:
            add_user(repo, name, "cinema", role)
        repo.add("tickets", show_id=1, user_id=3, seat=1, paid=350)
        repo.add("tickets", show_id=2, user_id=3, seat=2, paid=250, returned=1)
        repo.db.execute("PRAGMA user_version=1")


def schedule(repo):
    for show in repo.all("shows"):
        movie = repo.get("movies", show.movie_id)
        hall = repo.get("halls", show.hall_id)
        yield f"{show.id}. {movie.title} | {show.starts} | {hall.name} | {show.price} руб."


def free_seats(repo, show_id):
    show = repo.get("shows", show_id)
    hall = repo.get("halls", show.hall_id)
    occupied = {t.seat for t in repo.all("tickets") if t.show_id == show_id and not t.returned}
    return [n for n in range(1, hall.capacity + 1) if n not in occupied]


def sell(repo, buyer, show_id, seat):
    if seat not in free_seats(repo, show_id):
        raise ValueError("Место занято или отсутствует в зале")
    show = repo.get("shows", show_id)
    return repo.add("tickets", show_id=show_id, user_id=buyer.id, seat=seat, paid=show.price)


def tickets(repo, user):
    return [t for t in repo.all("tickets") if user.role != "viewer" or t.user_id == user.id]


def refund(repo, user, key):
    ticket = repo.get("tickets", key)
    if user.role == "viewer" and user.id != ticket.user_id:
        raise ValueError("Можно вернуть только свой билет")
    if ticket.returned:
        raise ValueError("Этот билет уже возвращён")
    repo.update("tickets", key, returned=1)


def catalog(repo, table):
    if table not in ("movies", "halls", "shows"):
        raise ValueError("Неизвестный справочник")
    return repo.all(table)


def edit_catalog(repo, user, table, action, key, data):
    if user.role != "admin":
        raise ValueError("Требуются права администратора")
    catalog(repo, table)
    if action == "3":
        repo.delete(table, key)
        return
    if any(isinstance(v, str) and not v.strip() for v in data.values()):
        raise ValueError("Пустое название")
    if table == "shows":
        repo.get("movies", data["movie_id"])
        repo.get("halls", data["hall_id"])
        data["starts"] = datetime.strptime(data["starts"], "%Y-%m-%d %H:%M").strftime("%Y-%m-%d %H:%M")
        if key and any(t.show_id == key for t in repo.all("tickets")):
            raise ValueError("По этому сеансу уже оформлены билеты")
    if table == "halls" and key:
        shows = {s.id for s in repo.all("shows") if s.hall_id == key}
        if any(t.show_id in shows and t.seat > data["capacity"] for t in repo.all("tickets")):
            raise ValueError("В истории билетов есть место за пределами новой вместимости")
    if action == "1":
        repo.add(table, **data)
    else:
        repo.update(table, key, **data)


def reports(repo):
    for show in repo.all("shows"):
        active = [t for t in repo.all("tickets") if t.show_id == show.id and not t.returned]
        capacity = repo.get("halls", show.hall_id).capacity
        yield f"Сеанс {show.id}: {len(active)}/{capacity} мест, выручка {sum(t.paid for t in active)} руб."

