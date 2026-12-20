from enum import StrEnum


class SendFeedbackResponse201DataKind(StrEnum):
    BUG = "bug"
    IDEA = "idea"
    MISSING_CAPABILITY = "missing_capability"

    def __str__(self) -> str:
        return str(self.value)
