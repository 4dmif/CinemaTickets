import hashlib
import hmac
import secrets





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
