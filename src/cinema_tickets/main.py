from getpass import getpass

from .db_config.connection import initialize
from .menu import session
from .repositories.repository import Repository
from .services.auth import add_user, authenticate


def main():
    repo = Repository()
    try:
        initialize(repo)
        while True:
            choice = input("\n1 Вход | 2 Регистрация зрителя | 0 Завершить: ")
            if choice == "0":
                break
            if choice not in ("1", "2"):
                continue
            login = input("Логин: ")
            password = getpass("Пароль: ")
            try:
                if choice == "2":
                    with repo.db:
                        add_user(repo, login, password)
                    print("Зритель зарегистрирован")
                else:
                    session(repo, authenticate(repo, login, password))
            except ValueError as error:
                print("Ошибка:", error)
    finally:
        repo.db.close()


if __name__ == "__main__":
    main()
