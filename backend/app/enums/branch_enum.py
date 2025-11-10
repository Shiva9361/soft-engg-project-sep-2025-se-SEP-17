from enum import Enum

class CrowdLevel(str, Enum):
    """Corresponds to the 'CrowdLevel' enum (E) in the UML."""
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    VERY_HIGH = "VERY_HIGH"