from enum import IntEnum


class Role(IntEnum):
    USER = 1
    ADMIN = 2


class UserStatus(IntEnum):
    PENDING = 0
    APPROVED = 1
    REJECTED = 2
    DELETED = 3