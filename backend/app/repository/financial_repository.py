from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import List
import itertools

from ..schemas.financial_schema import Transaction, FinancialTip
from ..enums.financial_enum import TransactionType, TipCategory


class TransactionRepository:
    """
    In-memory mock repository for transactions.
    """
    def __init__(self) -> None:
        self._storage: List[Transaction] = []
        self._seed_demo_data()

    def _seed_demo_data(self) -> None:
        if self._storage:
            return
        now = datetime.utcnow()
        counter = itertools.count(1)
        sample_data = [
            ("Groceries", Decimal("125.40"), TransactionType.DEBIT, "Weekly groceries"),
            ("Electricity", Decimal("68.75"), TransactionType.DEBIT, "Monthly utility bill"),
            ("Salary", Decimal("2400.00"), TransactionType.CREDIT, "Monthly salary"),
            ("Dining", Decimal("42.10"), TransactionType.DEBIT, "Dinner with friends"),
            ("Savings Transfer", Decimal("300.00"), TransactionType.TRANSFER, "Moved funds to savings"),
            ("Gym", Decimal("55.00"), TransactionType.DEBIT, "Monthly membership"),
            ("Stocks", Decimal("120.00"), TransactionType.DEBIT, "Invested in ETF"),
        ]
        for idx, (category, amount, tx_type, desc) in enumerate(sample_data, start=1):
            self._storage.append(
                Transaction(
                    transactionId=f"TX-{next(counter):04d}",
                    userId=1,
                    accountId=1001,
                    amount=amount,
                    type=tx_type,
                    category=category,
                    timestamp=now - timedelta(days=idx),
                    description=desc,
                )
            )

    async def findByUserId(self, userId: int, start: datetime, end: datetime) -> List[Transaction]:
        return [
            tx for tx in self._storage
            if tx.userId == userId and start <= tx.timestamp <= end
        ]


class FinancialTipRepository:
    """
    In-memory mock repository for financial tips.
    """
    def __init__(self) -> None:
        self._storage: List[FinancialTip] = []
        self._seed_demo_data()

    def _seed_demo_data(self) -> None:
        if self._storage:
            return
        now = datetime.utcnow()
        sample_tips = [
            ("Automate Savings", "Set up an automatic monthly transfer to grow your savings.", TipCategory.SAVING, 1),
            ("Audit Subscriptions", "Review recurring charges quarterly to cancel unused services.", TipCategory.EXPENSE_MANAGEMENT, 2),
            ("Diversify Portfolio", "Allocate funds into low-cost ETFs to mitigate risk.", TipCategory.INVESTMENT, 1),
            ("Snowball Debt", "Pay smallest debts first to build momentum.", TipCategory.DEBT_REDUCTION, 3),
            ("Tax Saving ELSS", "Invest in ELSS funds before fiscal year end for tax benefits.", TipCategory.TAX_PLANNING, 2),
        ]
        for idx, (title, content, category, priority) in enumerate(sample_tips, start=1):
            self._storage.append(
                FinancialTip(
                    tipId=f"TIP-{idx:03d}",
                    userId=1,
                    category=category,
                    title=title,
                    content=content,
                    priority=priority,
                    generatedAt=now - timedelta(hours=idx),
                    isRead=False,
                )
            )

    async def findByUserId(self, userId: int) -> List[FinancialTip]:
        return [tip for tip in self._storage if tip.userId == userId]

    async def save(self, tip: FinancialTip) -> FinancialTip:
        self._storage.append(tip)
        return tip

    async def markAsRead(self, tipId: str) -> None:
        for tip in self._storage:
            if tip.tipId == tipId:
                tip.isRead = True
                return