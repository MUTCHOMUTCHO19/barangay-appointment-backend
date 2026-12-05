# BARANGAY APPOINTMENT SYSTEM
# PROGRAMMING CONCEPTS AND IMPLEMENTATION

## 1. RESTful API

The system uses RESTful API principles through FastAPI.

REST organizes application functionality into resources. Each resource has an endpoint and uses HTTP methods to perform operations.

| HTTP Method | Purpose | Example |
|---|---|---|
| GET | Retrieve records | GET /users |
| POST | Create a record | POST /services |
| PUT | Update a record | PUT /appointments/1 |
| DELETE | Delete a record | DELETE /notifications/1 |

The API sends and receives structured JSON data.

## 2. Database Management Using MariaDB and SQLAlchemy

The system uses MariaDB as its relational database and SQLAlchemy as its Object Relational Mapper (ORM).

SQLAlchemy maps Python classes to database tables. This allows the application to interact with database records through Python objects and SQLAlchemy statements.

The database uses:

- Primary keys to uniquely identify records.
- Foreign keys to connect related tables.
- Unique constraints to prevent duplicate values.
- Relationships to represent connections between records.

Database operations include creating, retrieving, updating, and deleting records.

## 3. Pydantic Data Validation

Pydantic validates incoming API request data.

The system defines request models in `models.py`.

Examples of validation include:

- Required fields.
- Email format validation using `EmailStr`.
- Minimum and maximum string lengths.
- Numeric limits using `Field`.
- Optional fields for update operations.
- Allowed appointment status values.

Response models define the data returned by selected endpoints and help prevent internal fields, such as password hashes, from being exposed.

## 4. Asynchronous Programming

The system uses Python's `async` and `await` syntax with SQLAlchemy's asynchronous database engine.

Example:

```python
async def get_users():
    async with SessionLocal() as session:
        result = await session.execute(
            select(UserModel)
        )
        users = result.scalars().all()
        return users
```

The `async` keyword defines an asynchronous function.

The `await` keyword waits for an asynchronous operation to complete without blocking the event loop while the operation is pending.

This supports efficient handling of database operations and API requests.

## 5. HTTP Headers and Request Metadata

HTTP headers carry additional information with API requests.

The system uses headers for authentication and API access.

Examples:

```http
Authorization: Bearer ACCESS_TOKEN
X-API-Key: API_KEY
```

The Authorization header carries the JWT access token.

The X-API-Key header carries the API Key required by selected endpoints.

## 6. Cookies and Session Management

The system creates an HTTP-only cookie named `session_id` after successful login.

The cookie contains a randomly generated session token.

For security, the system stores the SHA-256 hash of the session token in the `user_sessions` table instead of storing the original token.

The session implementation supports:

- Creating a session during login.
- Retrieving the session cookie.
- Checking whether a session is active.
- Checking the session expiration.
- Deactivating the session during logout.
- Clearing the cookie during logout.

## 7. HTTP Status Codes and Error Handling

The API uses HTTP status codes to communicate request results.

Examples:

- 200: Successful request.
- 201: Resource successfully created.
- 401: Authentication required or invalid.
- 403: Access denied.
- 404: Resource not found.
- 422: Request validation error.

FastAPI's `HTTPException` is used to return structured error responses.

## 8. Path Parameters

Path parameters identify a specific resource in an endpoint.

Example:

```http
GET /users/5
```

The value `5` identifies the user whose record is requested.

Path parameters are used in endpoints for retrieving, updating, and deleting individual records.

## 9. Query Parameters

Query parameters provide optional filtering and pagination.

Examples:

```http
GET /users?search=Jade
GET /users?skip=0&limit=10
GET /schedules?is_available=true
```

They allow users to search records, filter results, and retrieve data in smaller pages.

## 10. Dependency Injection

FastAPI provides dependency injection through `Depends()`.

It allows reusable functions to be executed before an endpoint.

Examples include:

- Database session dependencies.
- Current authenticated user dependencies.
- Administrator permission checks.
- API Key verification.

This reduces repeated code and keeps endpoint logic organized.

## 11. Database Dependency

The system uses a database session to execute SQLAlchemy operations.

The `get_db()` function provides an asynchronous database session to endpoints that use it.

This helps manage database connections and ensures that sessions are closed after use.

## 12. Reusable Dependencies

The `dependencies.py` file contains reusable authentication and authorization functions.

Examples:

- `get_current_user()` verifies a JWT and retrieves the authenticated user.
- `get_current_admin()` checks whether the authenticated user has the administrator role.
- `verify_api_key()` checks whether a supplied API Key is valid and active.

These functions can be attached to endpoints through `Depends()`.

## 13. API Router and Modular Project Organization

The system organizes its endpoints into separate router files.

Examples:

- `routers/users.py`
- `routers/services.py`
- `routers/schedules.py`
- `routers/appointments.py`
- `routers/notifications.py`
- `routers/api_keys.py`

Each router manages a specific resource or module.

The main application registers these routers using `app.include_router()`.

This makes the application easier to maintain and expand.

## 14. Application Configuration

The system uses environment variables stored in a `.env` file for configuration.

These include:

- Database connection settings.
- JWT secret key.
- JWT algorithm.
- Access token expiration time.
- Administrator seed account settings.

Sensitive configuration values should not be committed to public source repositories.

## 15. Authentication Fundamentals

Authentication verifies the identity of a user.

The system authenticates users through the `/login` endpoint by checking the submitted email and password against the stored account information.

Inactive accounts and incorrect credentials are rejected.

## 16. User Registration and Password Security

Residents can register through the user registration endpoint.

Passwords are hashed using the Argon2 password hashing algorithm through `pwdlib`.

The system stores the password hash instead of the original password.

During login, the submitted password is verified against the stored hash.

## 17. Login and Bearer Token Authentication

After successful login, the system generates a JWT access token.

The client sends the token in the Authorization header when accessing protected endpoints.

The server verifies the token before allowing access.

## 18. JSON Web Token (JWT)

JWT is used to represent authenticated user information.

The system creates tokens containing:

- `sub`: The authenticated user's ID.
- `exp`: The token expiration time.

The token is signed using the configured secret key and algorithm.

The server checks the token's signature and expiration before accepting it.

## 19. OAuth2 in FastAPI

The system uses FastAPI's `OAuth2PasswordRequestForm` for login credentials and `OAuth2PasswordBearer` for bearer-token authentication.

OAuth2PasswordBearer extracts the bearer token from the Authorization header and makes it available to the authentication dependency.

## 20. Authorization and Access Control

Authorization determines what an authenticated user is allowed to do.

The system has two main roles:

**Admin**
- Manage user accounts.
- Manage barangay services.
- Manage official schedules.
- Manage appointments.
- Manage notifications.
- Manage API Keys.

**Resident**
- Register an account.
- Submit appointments.
- View their own appointment records.
- Access their own notifications.

The application uses role checks and ownership checks to restrict access to protected resources.

## 21. API Key Authentication

The system supports API Key authentication for selected service endpoints.

API Keys are generated securely and stored as SHA-256 hashes.

The client sends the API Key using the `X-API-Key` header.

The server hashes the submitted key and compares it with the stored hash. Inactive or invalid keys are rejected.

## 22. Summary

The Barangay Appointment System combines RESTful API design, relational database management, data validation, asynchronous programming, dependency injection, authentication, authorization, JWT, OAuth2, cookies, sessions, and API Key security.

These technologies work together to provide a modular backend system for managing barangay services and appointments.