from enum import Enum

class TransactionType(str, Enum):
    """Corresponds to the 'TransactionType' enum in the UML."""
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"
    TRANSFER = "TRANSFER"

class TipCategory(str, Enum):
    """Corresponds to the 'TipCategory' enum in the UML."""
    SAVING = "SAVING"
    INVESTMENT = "INVESTMENT"
    EXPENSE_MANAGEMENT = "EXPENSE_MANAGEMENT"
    DEBT_REDUCTION = "DEBT_REDUCTION"
    TAX_PLANNING = "TAX_PLANNING"