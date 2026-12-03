from dataclasses import dataclass


@dataclass
class Hall:
    id: int
    name: str
    capacity: int
