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


def reports(repo):
    for show in repo.all("shows"):
        active = [t for t in repo.all("tickets") if t.show_id == show.id and not t.returned]
        capacity = repo.get("halls", show.hall_id).capacity
        yield f"Сеанс {show.id}: {len(active)}/{capacity} мест, выручка {sum(t.paid for t in active)} руб."
