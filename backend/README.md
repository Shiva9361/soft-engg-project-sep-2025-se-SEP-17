# Backend Application Setup and Running Instructions

This document provides instructions on how to set up, configure, and run the backend application.

## Prerequisites

Before you begin, ensure you have the following installed on your system:

*   **Python 3.10+**: The application is developed using Python.
*   **pip**: Python's package installer (usually comes with Python).
*   **PostgreSQL**: The application uses PostgreSQL as its database. Ensure you have a PostgreSQL server running and accessible.
*   **Tesseract OCR Engine**: For cheque validation functionality, the Tesseract OCR engine must be installed on your system. Refer to the [Tesseract installation guide](https://tesseract-ocr.github.io/tessdoc/Installation.html) for your operating system.

## Setup Instructions

Follow these steps to get the backend application running on your local machine:

1.  **Navigate to the Backend Directory**:
    ```bash
    cd backend
    ```

2.  **Create a Virtual Environment (Recommended)**:
    It's good practice to use a virtual environment to manage project dependencies.
    ```bash
    python -m venv venv
    ```

3.  **Activate the Virtual Environment**:
    *   **On macOS/Linux**:
        ```bash
        source venv/bin/activate
        ```
    *   **On Windows**:
        ```bash
        .\venv\Scripts\activate
        ```

4.  **Install Dependencies**:
    Install all required Python packages using pip:
    ```bash
    pip install -r requirements.txt
    ```

5.  **Configure Environment Variables**:
    Create a `.env` file in the `backend/` directory (at the same level as `main.py` and `alembic.ini`). This file will store your database connection string and API keys.

    Example `.env` file:
    ```
    DATABASE_URL="postgresql+asyncpg://user:password@host:port/database_name"
    SECRET_KEY="your_super_secret_key_for_jwt"
    ALGORITHM="HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    REFRESH_TOKEN_EXPIRE_DAYS=7
    GROQ_API_KEY="your_groq_api_key"
    ALPHA_VANTAGE_API_KEY="your_alpha_vantage_api_key"
    GEOAPIFY_API_KEY="your_geoapify_api_key"
    ```
    *   Replace `user`, `password`, `host`, `port`, and `database_name` with your PostgreSQL credentials.
    *   Generate a strong `SECRET_KEY`.
    *   Obtain `GROQ_API_KEY` from [Groq](https://groq.com/).
    *   Obtain `ALPHA_VANTAGE_API_KEY` from [Alpha Vantage](https://www.alphavantage.co/).
    *   Obtain `GEOAPIFY_API_KEY` from [Geoapify](https://www.geoapify.com/).

6.  **Run Database Migrations**:
    Apply the database schema migrations using Alembic:
    ```bash
    alembic upgrade head
    ```
    This will create the necessary tables in your PostgreSQL database.

## Running the Application

Once the setup is complete, you can run the FastAPI application:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

*   `app.main:app`: Refers to the FastAPI application instance named `app` inside `main.py` within the `app` directory.
*   `--host 0.0.0.0`: Makes the server accessible from all network interfaces.
*   `--port 8000`: Runs the application on port 8000.
*   `--reload`: Enables auto-reloading on code changes (useful for development).

The backend application will now be running and accessible at `http://localhost:8000`.

## API Documentation

You can access the interactive API documentation (Swagger UI) at:

*   `http://localhost:8000/docs`

This documentation provides a detailed overview of all available endpoints, their request/response schemas, and allows you to test them directly.
