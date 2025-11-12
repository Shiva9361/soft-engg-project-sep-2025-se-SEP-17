from enum import Enum


class TransactionType(str, Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"
    TRANSFER = "TRANSFER"


class TipCategory(str, Enum):
    SAVING = "SAVING"
    INVESTMENT = "INVESTMENT"
    EXPENSE_MANAGEMENT = "EXPENSE_MANAGEMENT"
    DEBT_REDUCTION = "DEBT_REDUCTION"
    TAX_PLANNING = "TAX_PLANNING"