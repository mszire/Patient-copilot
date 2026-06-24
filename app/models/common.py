from enum import StrEnum


class Disposition(StrEnum):
    SELF_CARE = "SELF_CARE"
    TELEHEALTH = "TELEHEALTH"
    PRIMARY_CARE = "PRIMARY_CARE"
    URGENT_CARE = "URGENT_CARE"
    EMERGENCY = "EMERGENCY"


DISPOSITION_ORDER = [
    Disposition.SELF_CARE,
    Disposition.TELEHEALTH,
    Disposition.PRIMARY_CARE,
    Disposition.URGENT_CARE,
    Disposition.EMERGENCY,
]


class ConversationStatus(StrEnum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
