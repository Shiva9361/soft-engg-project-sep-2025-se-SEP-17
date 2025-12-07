from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repository.user_repository import UserRepository
from app.services.user_service import UserService
from app.services.auth_service import AuthenticationService
from app.security import token_manager
from app.config import settings


from .repository.account_repository import AccountRepository
from .services.account_service import AccountService
from .repository.user_repository import UserRepository

from .repository.account_repository import AccountRepository
from .repository.transaction_repository import TransactionRepository
from .services.account_service import AccountService
from .services.transaction_service import TransactionService

from .repository.loan_repository import LoanRepository
from .services.loan_service import LoanService, LoanEligibilityService, RiskScoringService

from .repository.branch_repository import BranchRepository
from .services.branch_service import BranchService, CrowdPredictionService
from .services.cheque_service import ChequeValidationService


from .repository.activity_log_repository import ActivityLogRepository
from .repository.metrics_repository import MetricsRepository
from .services.admin_service import AdminService

from .services.dashboard_service import DashboardService
from .repository.cashflow_repository import CashFlowRepository
from .services.cashflow_service import CashFlowForecastingService

from .services.activity_log_service import ActivityLogService

from .repository.leave_req_repository import LeaveRepository

# --- Dependency Resolvers ---


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    """Provides a UserRepository instance with an active DB session."""
    return UserRepository(db)


def get_auth_service(user_repo: UserRepository = Depends(get_user_repo)) -> AuthenticationService:
    """Provides an AuthenticationService instance."""
    # We inject the token_manager and the UserRepository
    return AuthenticationService(user_repo, token_manager)


def get_activity_log_repository(db: AsyncSession = Depends(get_db)) -> ActivityLogRepository:
    # ... definition ...
    return ActivityLogRepository(db)


def get_activity_log_service(
    activity_log_repo: ActivityLogRepository = Depends(
        get_activity_log_repository)
) -> ActivityLogService:
    # ... definition ...
    return ActivityLogService(activity_log_repo)


def get_user_service(
    user_repo: UserRepository = Depends(get_user_repo),
    auth_service: AuthenticationService = Depends(get_auth_service),
    activity_log_service: ActivityLogService = Depends(
        get_activity_log_service)
) -> UserService:
    """Provides a UserService instance."""
    return UserService(user_repo, auth_service, activity_log_service)


# ---- Account---

def get_account_repo(db: AsyncSession = Depends(get_db)) -> AccountRepository:
    """Provides an AccountRepository instance."""
    return AccountRepository(db)


def get_account_service(
    account_repo: AccountRepository = Depends(get_account_repo),
    user_repo: UserRepository = Depends(get_user_repo),
) -> AccountService:
    """Provides an AccountService instance."""
    return AccountService(account_repo, user_repo)

# --- Transaction ---


def get_transaction_repo(db: AsyncSession = Depends(get_db)) -> TransactionRepository:
    """Provides a TransactionRepository instance."""
    return TransactionRepository(db)


def get_transaction_service(
    # We pass the session here for atomic commit control
    db: AsyncSession = Depends(get_db),
    account_repo: AccountRepository = Depends(get_account_repo),
    transaction_repo: TransactionRepository = Depends(get_transaction_repo),
) -> TransactionService:
    """Provides a TransactionService instance."""
    return TransactionService(db, account_repo, transaction_repo)

# --- Loan ---


def get_loan_repo(db: AsyncSession = Depends(get_db)) -> LoanRepository:
    return LoanRepository(db)


def get_eligibility_service(
    user_repo: UserRepository = Depends(get_user_repo),
    account_repo: AccountRepository = Depends(get_account_repo),
    loan_repo: LoanRepository = Depends(get_loan_repo),
) -> LoanEligibilityService:
    return LoanEligibilityService(user_repo, account_repo, loan_repo, settings)


def get_risk_scoring_service() -> RiskScoringService:
    return RiskScoringService(settings)


def get_loan_service(
    loan_repo: LoanRepository = Depends(get_loan_repo),
    account_repo: AccountRepository = Depends(get_account_repo),
    eligibility_service: LoanEligibilityService = Depends(
        get_eligibility_service),
    risk_scoring_service: RiskScoringService = Depends(
        get_risk_scoring_service),
    activity_log_service: ActivityLogService = Depends(
        get_activity_log_service),
    transaction_service: TransactionService = Depends(
        get_transaction_service)
) -> LoanService:
    return LoanService(loan_repo, account_repo, eligibility_service, risk_scoring_service, activity_log_service, transaction_service)

# --- Branch ---


def get_branch_repo(db: AsyncSession = Depends(get_db)) -> BranchRepository:
    return BranchRepository(db)


def get_crowd_prediction_service(branch_repo: BranchRepository = Depends(get_branch_repo)) -> CrowdPredictionService:
    return CrowdPredictionService(branch_repo, settings)


def get_branch_service(
    branch_repo: BranchRepository = Depends(get_branch_repo),
    crowd_prediction_service: CrowdPredictionService = Depends(
        get_crowd_prediction_service)
) -> BranchService:
    return BranchService(branch_repo, crowd_prediction_service, settings)

# --- Cheque ---


from .repository.cheque_repository import ChequeRepository

def get_cheque_repo(db: AsyncSession = Depends(get_db)) -> ChequeRepository:
    return ChequeRepository(db)

def get_cheque_validation_service(
    cheque_repo: ChequeRepository = Depends(get_cheque_repo)
) -> ChequeValidationService:
    return ChequeValidationService(cheque_repo)


# --- Admin & Analytics ---

def get_activity_log_repository(db: AsyncSession = Depends(get_db)) -> ActivityLogRepository:
    """Provides an ActivityLogRepository instance with an active DB session."""
    # PASS THE DB SESSION
    return ActivityLogRepository(db)


def get_metrics_repository() -> MetricsRepository:
    """Provides a MetricsRepository instance (MOCK/In-Memory for now)."""
    # NOTE: Since MetricsRepo is in-memory/mock, it doesn't need 'db' unless you change it later.
    return MetricsRepository()


def get_admin_service(
    user_repo: UserRepository = Depends(get_user_repo),
    loan_repo: LoanRepository = Depends(get_loan_repo),
    transaction_repo: TransactionRepository = Depends(get_transaction_repo),
    activity_log_repo: ActivityLogRepository = Depends(
        get_activity_log_repository),  # Must be passed
    metrics_repo: MetricsRepository = Depends(
        get_metrics_repository)  # Must be passed
) -> AdminService:
    """Provides an AdminService instance with all required repos."""
    # Ensure all 5 required arguments are passed here:
    return AdminService(
        user_repo=user_repo,
        loan_repo=loan_repo,
        transaction_repo=transaction_repo,
        activity_log_repo=activity_log_repo,
        metrics_repo=metrics_repo  # Passing the dependency here
    )


def get_dashboard_service(
    account_repo: AccountRepository = Depends(get_account_repo),
    transaction_repo: TransactionRepository = Depends(get_transaction_repo),
    loan_repo: LoanRepository = Depends(get_loan_repo),
    user_repo: UserRepository = Depends(get_user_repo)
) -> DashboardService:
    """Provides a DashboardService instance by injecting all required repositories."""
    return DashboardService(account_repo, transaction_repo, loan_repo, user_repo)

# --- Cashflow ---


def get_cashflow_repo(db: AsyncSession = Depends(get_db)) -> CashFlowRepository:
    return CashFlowRepository(db)


def get_cashflow_service(
    cashflow_repo: CashFlowRepository = Depends(get_cashflow_repo),
) -> CashFlowForecastingService:
    return CashFlowForecastingService(cashflow_repo, settings)


def get_activity_log_service(
    activity_log_repo: ActivityLogRepository = Depends(
        get_activity_log_repository)
) -> ActivityLogService:
    return ActivityLogService(activity_log_repo)


def get_leave_repo(db: AsyncSession = Depends(get_db)) -> LeaveRepository:
    """Provides a LeaveRepository instance with an active DB session."""
    # It instantiates the LeaveRepository, passing the active DB session (db) to its constructor.
    return LeaveRepository(db)