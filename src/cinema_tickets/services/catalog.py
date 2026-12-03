from datetime import datetime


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
