from dataclasses import dataclass


@dataclass
class Movie:
    id: int
    title: str


@dataclass
class Hall:
    id: int
    name: str
    capacity: int


@dataclass
class Show:
    id: int
    movie_id: int
    hall_id: int
    starts: str
    price: int


@dataclass
class User:
    id: int
    login: str
    password_hash: str
    role: str


@dataclass
class Ticket:
    id: int
    show_id: int
    user_id: int
    seat: int
    paid: int
    returned: int

