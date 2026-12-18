from enum import StrEnum


class NotFoundReason(StrEnum):
    NONEXISTENT = "nonexistent"
    OPTED_OUT = "opted_out"
    PRIVATE = "private"
    UNAVAILABLE = "unavailable"

    def __str__(self) -> str:
        return str(self.value)
