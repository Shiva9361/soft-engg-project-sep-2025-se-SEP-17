# System Architecture

This document outlines the high-level architecture of the Banking Application.

## Architecture Diagram

```mermaid
graph TD
    subgraph "Client Layer"
        Browser["Web Browser (User/Admin)"]
        Frontend["Frontend Application (Vue 3 + Vite)"]
    end

    subgraph "API Layer"
        API["Backend API (FastAPI)"]
        Router["API Routers"]
    end

    subgraph "Service Layer"
        AuthService["Auth Service"]
        UserService["User Service"]
        AccountService["Account Service"]
        TxService["Transaction Service"]
        LoanService["Loan Service"]
        BranchService["Branch Service"]
        CashflowService["Cashflow Service"]
        FinService["Financial Advisory Service"]
        ChatbotService["Chatbot Service"]
        ChequeService["Cheque Service"]
        AdminService["Admin Service"]
    end

    subgraph "Data Layer"
        ORM["SQLAlchemy (Async)"]
        DB[("Database (PostgreSQL)")]
    end

    subgraph "External Services"
        Groq["Groq API (GenAI)"]
        AlphaVantage["Alpha Vantage API (Financial Data)"]
    end

    %% Connections
    Browser -->|HTTP/HTTPS| Frontend
    Frontend -->|REST API| API
    API --> Router

    Router --> AuthService
    Router --> UserService
    Router --> AccountService
    Router --> TxService
    Router --> LoanService
    Router --> BranchService
    Router --> CashflowService
    Router --> FinService
    Router --> ChatbotService
    Router --> ChequeService
    Router --> AdminService

    AuthService --> ORM
    UserService --> ORM
    AccountService --> ORM
    TxService --> ORM
    LoanService --> ORM
    BranchService --> ORM
    CashflowService --> ORM
    FinService --> ORM
    ChatbotService --> ORM
    ChequeService --> ORM
    AdminService --> ORM

    ORM --> DB

    FinService -->|API Call| AlphaVantage
    ChatbotService -->|API Call| Groq
    FinService -->|API Call| Groq
```

## Component Description

### Client Layer
- **Frontend Application**: Built with **Vue 3** and **Vite**, using **Bootstrap** for styling. It handles user interactions, routing (Vue Router), and communicates with the backend via REST API.

### API Layer
- **Backend API**: Built with **FastAPI**, serving as the entry point for all client requests.
- **Routers**: Organize endpoints by functionality (Users, Accounts, Loans, etc.).

### Service Layer
- Contains the core business logic.
- **Auth Service**: Handles authentication and security.
- **Financial Advisory & Chatbot Services**: Integrate with external AI and financial data providers.

### Data Layer
- **SQLAlchemy**: Used as the ORM for asynchronous database interactions.
- **Database**: Relational database (likely PostgreSQL) storing application data.

### External Services
- **Groq API**: Used for Generative AI features (Chatbot, Financial Insights).
- **Alpha Vantage**: Used for fetching real-time financial market data.
