from enum import Enum


class MessageSender(str, Enum):
    USER = "USER"
    BOT = "BOT"
    SYSTEM = "SYSTEM"