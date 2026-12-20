from enum import StrEnum


class FeedbackStatus(StrEnum):
    DECLINED = "declined"
    NEW = "new"
    SHIPPED = "shipped"
    TRIAGED = "triaged"

    def __str__(self) -> str:
        return str(self.value)
