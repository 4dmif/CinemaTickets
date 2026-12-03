from dataclasses import dataclass


@dataclass
class Show:
    id: int
    movie_id: int
    hall_id: int
    starts: str
    price: int
