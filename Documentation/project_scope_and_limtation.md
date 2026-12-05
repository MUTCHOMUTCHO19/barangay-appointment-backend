# Project Scope and Limitations

## 1. Project Scope

The Barangay Appointment System is a backend application designed to organize and manage barangay services and resident appointments.

The system provides RESTful API endpoints for administrators and residents to perform authorized operations.

### Included Features

- User registration and account management
- Administrator and Resident roles
- Secure password hashing
- JWT and OAuth2 authentication
- API Key authentication
- Cookie and session management
- Barangay service management
- Official schedule management
- Resident appointment requests
- Appointment status management
- Notification management
- Search, filtering, and pagination
- Input validation and error handling
- Database storage using MariaDB
- Interactive API documentation using Swagger UI

## 2. System Users

### Administrator

The Administrator manages user accounts, barangay services, official schedules, appointments, notifications, and API keys.

### Resident

The Resident can register, authenticate, request appointments, view permitted appointment information, and access personal notifications.

## 3. System Limitations

- The project focuses on backend development and RESTful API operations.
- It does not currently include a separate public-facing frontend website or mobile application.
- Appointment requests depend on available official schedules.
- The system does not include online payment processing.
- Notifications are stored and managed through the database; automatic SMS and email delivery are not included.
- The application requires a running MariaDB server and an active backend server.

## 4. Intended Users

The system is intended for barangay administrators, authorized officials, and residents who need an organized way to manage and request barangay services.

## 5. Development Scope

The project demonstrates backend programming concepts using Python, FastAPI, MariaDB, SQLAlchemy, Pydantic, and Uvicorn, including asynchronous database operations, authentication, authorization, and RESTful API development.