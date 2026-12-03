from dataclasses import dataclass


@dataclass
class Ticket:
    id: int
    show_id: int
    user_id: int
    seat: int
    paid: int
    returned: int
