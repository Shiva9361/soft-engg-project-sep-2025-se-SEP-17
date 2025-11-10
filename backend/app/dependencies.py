from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repository.user_repository import UserRepository
from app.services.user_service import UserService
from app.services.auth_service import AuthenticationService
from app.security import token_manager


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


from .repository.activity_log_repository import ActivityLogRepository
from .repository.metrics_repository import MetricsRepository
from .services.admin_service import AdminService

# --- Dependency Resolvers ---

def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    """Provides a UserRepository instance with an active DB session."""
    return UserRepository(db)

def get_auth_service(user_repo: UserRepository = Depends(get_user_repo)) -> AuthenticationService:
    """Provides an AuthenticationService instance."""
    # We inject the token_manager and the UserRepository
    return AuthenticationService(user_repo, token_manager)

def get_user_service(
    user_repo: UserRepository = Depends(get_user_repo),
    auth_service: AuthenticationService = Depends(get_auth_service)
) -> UserService:
    """Provides a UserService instance."""
    return UserService(user_repo, auth_service)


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
    db: AsyncSession = Depends(get_db), # We pass the session here for atomic commit control
    account_repo: AccountRepository = Depends(get_account_repo),
    transaction_repo: TransactionRepository = Depends(get_transaction_repo),
) -> TransactionService:
    """Provides a TransactionService instance."""
    return TransactionService(db, account_repo, transaction_repo)

# --- Loan ---

def get_loan_repo(db: AsyncSession = Depends(get_db)) -> LoanRepository:
    return LoanRepository(db)

def get_eligibility_service() -> LoanEligibilityService:
    return LoanEligibilityService()

def get_risk_scoring_service() -> RiskScoringService:
    return RiskScoringService()

def get_loan_service(
    loan_repo: LoanRepository = Depends(get_loan_repo),
    eligibility_service: LoanEligibilityService = Depends(get_eligibility_service),
    risk_scoring_service: RiskScoringService = Depends(get_risk_scoring_service),
) -> LoanService:
    return LoanService(loan_repo, eligibility_service, risk_scoring_service)

# --- Branch ---

def get_branch_repo(db: AsyncSession = Depends(get_db)) -> BranchRepository:
    return BranchRepository(db)

def get_crowd_prediction_service(branch_repo: BranchRepository = Depends(get_branch_repo)) -> CrowdPredictionService:
    return CrowdPredictionService(branch_repo)

def get_branch_service(
    branch_repo: BranchRepository = Depends(get_branch_repo),
    crowd_prediction_service: CrowdPredictionService = Depends(get_crowd_prediction_service)
) -> BranchService:
    return BranchService(branch_repo, crowd_prediction_service)



# --- Admin & Analytics ---

def get_activity_log_repository() -> ActivityLogRepository:
    """Provides an ActivityLogRepository instance with dummy data."""
    return ActivityLogRepository()

def get_metrics_repository() -> MetricsRepository:
    """Provides a MetricsRepository instance with dummy data."""
    return MetricsRepository()

def get_admin_service(
    user_service: UserService = Depends(get_user_service),
    activity_log_repository: ActivityLogRepository = Depends(get_activity_log_repository),
    metrics_repository: MetricsRepository = Depends(get_metrics_repository)
) -> AdminService:
    """Provides an AdminService instance."""
    return AdminService(user_service, activity_log_repository, metrics_repository)



