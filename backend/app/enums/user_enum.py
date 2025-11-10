from enum import Enum

class UserRole(str, Enum):
    """Defines the roles a user can have in the system."""
    CUSTOMER = "CUSTOMER"
    EMPLOYEE = "EMPLOYEE"
    BRANCH_OFFICER = "BRANCH_OFFICER"
    ADMIN = "ADMIN"