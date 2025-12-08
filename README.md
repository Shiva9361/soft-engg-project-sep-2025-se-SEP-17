# 💼 SmartBank Portal 

The **SmartBank Portal** is a modern web application built with **Vue.js**, designed to empower employees in managing essential banking operations such as **cheque validation**, **loan disbursements**, and **cash flow analysis**.  
It provides real-time dashboards with AI-driven insights and interactive visualizations to support better financial decision-making.

---

## 🚀 Features

✨ **Employee Dashboard** – Centralized view for managing daily banking activities.  
📊 **Cash Flow Forecast** – Interactive Recharts-based visualization for inflows/outflows.  
🧾 **Cheque Validation** – AI-assisted cheque verification and approval tracking.  
💸 **Loan Disbursement** – Monitor and process loan disbursements efficiently.  
🤖 **AI Insights** – Predictive analytics for upcoming trends and expense management.  
💬 **Smart Chatbot** – AI-powered assistant for quick customer support and FAQs.  
📍 **Bank Locator** – Locate nearby branches and ATMs with integrated map support.  
🧭 **Responsive Design** – Fully optimized for desktop and tablet interfaces.

---

## ⚙️ Installation and Setup

### 🧠 Prerequisites
Make sure you have the following installed:
- **Node.js** (v16 or later)
- **npm** (Node Package Manager)

---

### 🪄 Step 1: Clone the Repository
```bash
git clone https://github.com/Shiva9361/soft-engg-project-sep-2025-se-SEP-17.git
cd frontend
```
---
### 🚀 Step 2: Install Dependencies
Run the following command in your project directory:
```bash
npm install
```
### ▶️ Step 3: Run the Development Server

Start the development server using:

```bash
npm run serve
```
Once compiled successfully, open your browser and visit:

👉 http://localhost:8080/

---

### 🐍 Backend Setup

#### 1. Navigate to the Backend Directory
```bash
cd backend
```

#### 2. Create and Activate a Virtual Environment
It is recommended to use a virtual environment to manage dependencies.

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate
```

**macOS/Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Database Setup (PostgreSQL)

Ensure you have PostgreSQL installed and running. Create a database named `banking_db` (or as preferred) and note down your credentials.

#### 5. Configure Environment Variables
Create a `.env` file in the `backend/app/` directory (i.e., `backend/app/.env`).
Copy the following template and adjust if necessary:

```ini
# Database Configuration
POSTGRES_USER=shiva
POSTGRES_PASSWORD=password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=banking_db

# API Keys (Replace with your actual keys)
GROQ_API_KEY=your_groq_api_key
GEOAPIFY_API_KEY=your_geoapify_api_key
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_api_key
```

#### 6. Initialize and Seed the Database
Run the seed scripts to set up the database schema and populate it with test data.
**Note:** `seed_user.py` drops and recreates all tables, so run it first to reset the database.

```bash
# 1. Reset DB and create users (Admin, Employees, Customers)
python seed_user.py

# 2. Add Branches
python seed_branch.py

# 3. Add other test data (optional but recommended)
python seed_loan.py
python seed_account_transaction.py
python seed_cashflow.py
```

#### 7. Run the Server
Start the FastAPI backend server:
```bash
python -m uvicorn app.main:app --reload
```
The API will be available at `http://localhost:8000`.
API Documentation (Swagger UI): `http://localhost:8000/docs`

#### 8. Database Migrations (Alembic)
The `seed_user.py` script automatically resets the database schema for development.
If you need to manage schema changes or sync with the migration history, use Alembic.

**To sync Alembic after seeding:**
```bash
alembic stamp head
```

**To apply new migrations:**
```bash
alembic upgrade head
```

---

## 🧪 Test Summary & How To Run Tests

This project includes comprehensive test suites for the backend (PyTest) and the frontend (Vitest). CI is configured to run all tests on every branch push and pull request.

### Backend (PyTest)
- Location: `backend/tests/`
- Auto-discovery: Files named `test_*.py`

Run locally on Windows PowerShell:
```powershell
# From repository root
cd "D:\IITM\Degree\SE Project\Code\soft-engg-project-sep-2025-se-SEP-17"

# Create & activate virtual environment (recommended)
python -m venv backend\.venv
& "backend/.venv/Scripts/Activate.ps1"

# Install dependencies
pip install -r backend/requirements.txt

# Run tests
pytest -q

# Run tests with coverage (HTML + XML)
pytest --cov=app --cov-report=html --cov-report=xml -q
```
- Coverage HTML report: `htmlcov/index.html`
- Coverage XML: `coverage.xml`

### Frontend (Vitest)
- Location: `frontend/tests/`
- Config: `frontend/vitest.config.js` (jsdom, Vue plugin)

Run locally:
```powershell
cd frontend
npm install

# Unit tests
npm run test:unit

# Coverage report
npm run test:coverage
```

### Continuous Integration (CI)
- Workflow: `.github/workflows/pytest.yml`
- Runs backend tests on Python 3.10 & 3.11
- Runs frontend tests on Node.js 18 & 20
- Triggers on all branches for `push` and `pull_request`

### Known Skipped Tests (documented in CI)
- Backend:
	- `backend/tests/services/test_cashflow_service.py` – skips ChatGroq-dependent cashflow forecasting that requires external Groq client.
	- `backend/tests/services/test_chatbot_service.py` – skips ChatGroq-dependent chatbot flows requiring external Groq client.
	- `backend/tests/services/test_cheque_service.py` – skips Groq Vision-dependent cheque validation requiring external Groq client.
	- `backend/tests/services/test_financial_service.py` – skips ChatGroq-dependent financial advisory flows requiring external Groq client.
	- `backend/tests/services/test_loan_service.py` – skips ChatGroq-dependent loan eligibility/risk scoring requiring external Groq client.
- Frontend:
	- `tests/views/BranchMap.test.js` – skipped because Leaflet icon assets require browser-specific handling not available in jsdom.
	- `tests/views/TransferMoney.test.js` – placeholder suite, intentionally skipped until feature implementation.

To verify CI on GitHub:
1. Push your changes to any branch
2. Open the repository → Actions tab
3. Confirm both backend and frontend jobs pass

### Tips
- If venv activation is blocked: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`
- Clean caches when needed: `.pytest_cache/`, `htmlcov/`, `frontend/coverage/`
- Use `npm ci` for reproducible frontend installs
