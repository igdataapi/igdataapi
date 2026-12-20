from enum import StrEnum


class ListFeedbackStatus(StrEnum):
    DECLINED = "declined"
    NEW = "new"
    SHIPPED = "shipped"
    TRIAGED = "triaged"

    def __str__(self) -> str:
        return str(self.value)
