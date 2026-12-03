from getpass import getpass
import sqlite3

from export import export_tickets
from repository import Repository
import services as cinema


def number(label):
    return int(input(label + ": "))


def catalog_menu(repo, user):
    tables = {"1": "movies", "2": "halls", "3": "shows"}
    table = tables.get(input("1 Фильмы | 2 Залы | 3 Сеансы: "))
    if not table:
        return
    for row in cinema.catalog(repo, table):
        print(row)
    action = input("1 Добавить | 2 Изменить | 3 Удалить | 0 Назад: ")
    if action not in ("1", "2", "3"):
        return
    key = None if action == "1" else number("ID записи")
    data = {}
    if action != "3":
        if table == "movies":
            data = dict(title=input("Название: ").strip())
        elif table == "halls":
            data = dict(name=input("Название: ").strip(), capacity=number("Число мест"))
        else:
            data = dict(movie_id=number("ID фильма"), hall_id=number("ID зала"),
                        starts=input("Начало (ГГГГ-ММ-ДД ЧЧ:ММ): "), price=number("Цена, руб."))
    cinema.edit_catalog(repo, user, table, action, key, data)
    print("Справочник обновлён")


def session(repo, user):
    while True:
        print(f"\n{user.login} | 1 Расписание | 2 Места | 3 Купить | 4 Билеты | 5 Возврат | 0 Выйти")
        if user.role == "admin":
            print("6 Справочники | 7 Выручка и загрузка | 8 Экспорт")
        choice = input("> ")
        try:
            with repo.db:
                if choice == "0":
                    return
                if choice == "1":
                    print(*cinema.schedule(repo), sep="\n")
                elif choice == "2":
                    print("Свободные места:", *cinema.free_seats(repo, number("Сеанс")))
                elif choice == "3":
                    buyer = user
                    if user.role != "viewer":
                        buyer = cinema.find_buyer(repo, input("Логин покупателя: "))
                    key = cinema.sell(repo, buyer, number("Сеанс"), number("Место"))
                    print("Оформлен билет №", key)
                elif choice == "4":
                    for t in cinema.tickets(repo, user):
                        status = "возвращён" if t.returned else "действует"
                        print(f"№{t.id} | сеанс {t.show_id} | место {t.seat} | {t.paid} руб. | {status}")
                elif choice == "5":
                    cinema.refund(repo, user, number("Номер билета"))
                    print("Возврат оформлен")
                elif choice == "6" and user.role == "admin":
                    catalog_menu(repo, user)
                elif choice == "7" and user.role == "admin":
                    print(*cinema.reports(repo), sep="\n")
                elif choice == "8" and user.role == "admin":
                    print("Файлы сохранены в", export_tickets(repo))
                else:
                    print("Выберите пункт своего меню")
        except sqlite3.IntegrityError:
            print("Проверьте уникальность записи, связанные данные и положительные значения.")
        except ValueError as error:
            print("Ошибка:", error)


def main():
    repo = Repository()
    try:
        cinema.initialize(repo)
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
                        cinema.add_user(repo, login, password)
                    print("Зритель зарегистрирован")
                else:
                    session(repo, cinema.authenticate(repo, login, password))
            except ValueError as error:
                print("Ошибка:", error)
    finally:
        repo.db.close()


if __name__ == "__main__":
    main()

