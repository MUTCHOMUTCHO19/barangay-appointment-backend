# BARANGAY APPOINTMENT SYSTEM
# SYSTEM ARCHITECTURE

## 1. Architecture Overview

The Barangay Appointment System follows a modular backend architecture. It uses FastAPI to handle HTTP requests, SQLAlchemy to communicate with the MariaDB database, and Pydantic to validate incoming data and structure API responses.

The application separates its responsibilities into routers, database operations, authentication dependencies, and data validation models.

## 2. Architecture Components

### A. Client Layer
The client communicates with the backend through HTTP requests. During development and testing, Swagger UI serves as the interactive API client.

### B. API Layer
FastAPI receives HTTP requests and directs them to the appropriate API router.

### C. Router Layer
The routers organize endpoints by system module:

- users.py
- services.py
- schedules.py
- appointments.py
- notifications.py
- api_keys.py

### D. Validation Layer
Pydantic models in models.py validate incoming request data and define response structures.

### E. Authentication and Authorization Layer
The dependencies.py module provides reusable security dependencies, including:

- JWT token verification
- Current-user identification
- Administrator authorization
- API Key verification

### F. Database Layer
The dbEngine.py module handles database configuration, SQLAlchemy ORM models, asynchronous database connections, and database operations.

### G. Database
MariaDB stores the application's persistent records in seven interconnected tables.

## 3. Request Processing Flow

1. A client sends an HTTP request.
2. FastAPI receives the request.
3. The appropriate router handles the endpoint.
4. Authentication and authorization dependencies are executed when required.
5. Pydantic validates the request data.
6. The application performs database operations through SQLAlchemy.
7. MariaDB processes the database query.
8. FastAPI returns the appropriate HTTP response.

## 4. Architecture Diagram

```text
             CLIENT / SWAGGER UI
                      |
                      v
                FASTAPI APP
                      |
          +-----------+-----------+
          |                       |
          v                       v
     API ROUTERS           SECURITY LAYER
          |                dependencies.py
          |                - JWT
          |                - OAuth2
          |                - API Key
          |                - Role Checks
          |
          v
     PYDANTIC MODELS
        models.py
          |
          v
     DATABASE LAYER
       dbEngine.py
          |
          v
       SQLALCHEMY
          |
          v
        MARIADB
          |
          v
      SEVEN DATABASE TABLES
```

## 5. Modular Organization

The project uses separate Python modules to make the application easier to maintain, understand, test, and extend.

Each router handles a specific resource, while shared authentication and database functions can be reused across multiple endpoints.

## 6. Database Communication

The system uses SQLAlchemy's asynchronous database engine and AsyncSession to communicate with MariaDB.

Database operations use asynchronous functions and `await` where appropriate, allowing the application to handle database operations without blocking the event loop.

## 7. Security Architecture

The system uses multiple security mechanisms:

- Password hashing for account protection.
- JWT Bearer tokens for authenticated requests.
- OAuth2 password flow for obtaining access tokens.
- Role-based access control for Admin and Resident permissions.
- API Key authentication for selected protected endpoints.
- HTTP-only cookies and database-backed sessions.

## 8. Conclusion

The modular architecture separates API handling, validation, security, and database operations. This organization improves maintainability and supports the development of a secure and organized barangay appointment management backend.