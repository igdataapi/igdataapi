from enum import StrEnum


class SendFeedbackResponse201DataStatus(StrEnum):
    NEW = "new"

    def __str__(self) -> str:
        return str(self.value)
