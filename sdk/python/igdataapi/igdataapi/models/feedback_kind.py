from enum import StrEnum


class FeedbackKind(StrEnum):
    BUG = "bug"
    IDEA = "idea"
    MISSING_CAPABILITY = "missing_capability"

    def __str__(self) -> str:
        return str(self.value)
