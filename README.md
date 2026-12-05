# Barangay Appointment System

## 1. Project Description

The Barangay Appointment System is a web-based backend application developed using Python, FastAPI, and MariaDB. It is designed to manage barangay services, official schedules, resident appointments, notifications, and user authentication.

The system provides RESTful API endpoints that allow authorized users to manage information and perform appointment-related transactions efficiently.

## 2. Project Objectives

- To develop a centralized appointment management system for barangay services.
- To allow residents to request appointments online.
- To enable administrators to manage users, services, schedules, and appointments.
- To provide secure authentication and role-based access control.
- To maintain organized records using a relational database.
- To demonstrate RESTful API development and backend programming concepts.

## 3. System Features

- User registration and management
- Admin and Resident roles
- Secure password hashing
- JWT Bearer Token authentication
- OAuth2 password authentication
- API Key authentication
- Cookie and session management
- Service management
- Official schedule management
- Appointment management
- Notification management
- Search, filtering, and pagination
- Input validation and error handling
- Interactive API documentation using Swagger UI

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| MariaDB | Relational database |
| SQLAlchemy | Object Relational Mapper |
| Pydantic | Data validation and serialization |
| Uvicorn | ASGI application server |
| PyJWT | JWT creation and verification |
| pwdlib | Password hashing |
| Asyncmy | Asynchronous MariaDB driver |

## 5. System Modules

1. **User Management** – Handles user registration, user information, and account management.
2. **Service Management** – Manages barangay services offered to residents.
3. **Schedule Management** – Manages official appointment schedules and availability.
4. **Appointment Management** – Handles appointment requests and their status.
5. **Notification Management** – Manages notifications for users.
6. **API Key Management** – Creates and manages API keys for protected API operations.

## 6. User Roles

### Administrator
- Manage user accounts.
- Manage barangay services.
- Manage official schedules.
- View and manage appointments.
- Manage notifications.
- Manage API keys.

### Resident
- Register an account.
- Log in securely.
- Request appointments.
- View permitted appointment information.
- Access personal notifications.

## 7. Database Overview

The system uses MariaDB with seven main tables:

| Table | Description |
|---|---|
| users | Stores administrator and resident accounts |
| services | Stores available barangay services |
| schedules | Stores official appointment schedules |
| appointments | Stores resident appointment requests |
| notifications | Stores user notifications |
| api_keys | Stores hashed API keys |
| user_sessions | Stores hashed session tokens and session information |

See `documentation/ERD.png` for the Entity Relationship Diagram.

## 8. Project Structure

```text
FINAL_PROJECT/
│
├── routers/
│   ├── users.py
│   ├── services.py
│   ├── schedules.py
│   ├── appointments.py
│   ├── notifications.py
│   └── api_keys.py
│
├── documentation/
│   └── ERD.png
│
├── main.py
├── dbEngine.py
├── models.py
├── dependencies.py
├── sample_data.sql
├── barangay_appointment.sql
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## 9. Installation and Configuration

### Requirements

- Python
- MariaDB Server
- Visual Studio Code or another Python IDE

### Step 1: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 2: Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create or configure the `.env` file with the database connection information, JWT secret, token algorithm, token expiration, and administrator seed settings.

Do not publish real database passwords or JWT secrets.

### Step 5: Create the Database

```sql
CREATE DATABASE barangay_appointment;
```

### Step 6: Start the Application

```bash
uvicorn main:app --reload
```

The application initializes its database tables and administrator account through its startup process.

## 10. Running the Application

After starting the server, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Swagger UI allows users to inspect, test, and execute the available API endpoints.

## 11. Authentication and Authorization

The system implements several security mechanisms:

- Password hashing to protect stored passwords.
- OAuth2 password flow for login.
- JWT Bearer tokens for authenticated API requests.
- Role-based authorization for Admin and Resident users.
- API Key authentication using the `X-API-Key` header.
- HTTP-only cookies and database-backed sessions.

## 12. Database Backup and Sample Data

The project includes:

- `barangay_appointment.sql` – Database export.
- `sample_data.sql` – Additional demonstration records.
- `documentation/ERD.png` – Database relationship diagram.

## 13. API Documentation

The API endpoints are organized into six modules:

- Users
- Services
- Schedules
- Appointments
- Notifications
- API Keys

For complete endpoint details, request parameters, authentication requirements, and response examples, open Swagger UI at `/docs`.

## 14. Project Information

**Project Title:** Barangay Appointment System

**Course:** Integrative Programming and Technologies

**Backend Framework:** FastAPI

**Database:** MariaDB

**Programming Language:** Python