from enum import StrEnum


class BatchErrorCode(StrEnum):
    BAD_REQUEST = "bad_request"
    BUSY = "busy"
    CAPACITY_SHARE = "capacity_share"
    NOT_FOUND = "not_found"
    NO_CREDITS = "no_credits"
    UPSTREAM_ERROR = "upstream_error"
    UPSTREAM_RATE_LIMITED = "upstream_rate_limited"

    def __str__(self) -> str:
        return str(self.value)
