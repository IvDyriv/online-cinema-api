🎬 Online Cinema API

Backend API for an Online Cinema platform built with FastAPI, SQLAlchemy (async), and JWT authentication.

This project focuses on a production-ready authentication and user management system, following real-world backend practices.

🚀 Tech Stack

Python 3.12
FastAPI
SQLAlchemy (async)
PostgreSQL
Alembic (migrations)
JWT (access + refresh tokens)
Docker & Docker Compose
Swagger / OpenAPI

✅ Implemented Features (Accounts / Auth)

This project implements more than the required 6–8 features, focusing on authentication and user management.
🔐 Authentication & Authorization
User registration with email
Email uniqueness validation
Account activation via token
Activation token expiration handling
Resend activation token
JWT authentication
Access token
Refresh token
Refresh token rotation
Logout with refresh token revocation
Protected endpoints using Bearer auth
/me endpoint (current authenticated user info)

👤 User Management
User CRUD API:

Create user
Get user
List users
Update user
Delete user

User groups / roles:
USER
MODERATOR
ADMIN

Role stored as:
Enum
Foreign key relationship

👤 User Management

User CRUD API:
Create user
Get user
List users
Update user
Delete user

User groups / roles:
USER
MODERATOR
ADMIN

Role stored as:
Enum
Foreign key relationship

🗄 Database & Models

Async SQLAlchemy setup
Alembic migrations

Implemented entities:
User
UserGroup
ActivationToken
RefreshToken

📌 API Endpoints (Auth)
Auth endpoints
POST   /auth/register
POST   /auth/activate
POST   /auth/resend-activation
POST   /auth/login
POST   /auth/refresh
POST   /auth/logout
GET    /me

All protected endpoints require:
Authorization: Bearer <access_token>

📖 Swagger Documentation
Swagger UI is available at:
http://127.0.0.1:8010/docs
All endpoints, request schemas, and responses are fully documented.

🐳 Docker Setup

Run the project with Docker Compose:
docker-compose up --build

Services included:
FastAPI app
PostgreSQL database

🧪 Testing & Validation
Database health check endpoint

 📦 Installation
```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

🧠 Notes

This project was implemented as part of a portfolio assignment, where the requirement was to select and implement 6–8 core features of an Online Cinema system.
The focus was intentionally placed on:
Authentication flows
Security best practices
Clean architecture
Real-world backend patterns

🛠 Planned Improvements
Password reset flow (request + confirm)
Change password endpoint
Password complexity validation
Background jobs (Celery / celery-beat)
Email service integration
CI/CD and automated tests

👨‍💻 Author

Ivan Dyriv
GitHub: https://github.com/IvDyriv