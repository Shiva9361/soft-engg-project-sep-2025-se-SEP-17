from enum import Enum

class AlertSeverity(str, Enum):
    """Defines the possible severity levels for fraud alerts."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

