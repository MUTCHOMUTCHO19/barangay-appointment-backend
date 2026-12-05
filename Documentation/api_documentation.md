# BARANGAY APPOINTMENT SYSTEM
# API DOCUMENTATION

## 1. API Overview

The Barangay Appointment System provides RESTful API endpoints developed using FastAPI.

The API allows users to manage accounts, services, schedules, appointments, notifications, and API keys.

**Base URL:** `http://127.0.0.1:8000`

**API Testing Interface:** `http://127.0.0.1:8000/docs`

## 2. Authentication Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /login | Authenticate a user and generate a JWT access token and session cookie | Public |
| GET | /session | Verify the current cookie-based session | Session cookie |
| POST | /logout | Deactivate the current session and clear its cookie | Session cookie |

## 3. User Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /users | Register a resident account | Public |
| GET | /users | Retrieve users with search and pagination | Admin |
| GET | /users/{user_id} | Retrieve a specific user | Admin |
| PUT | /users/{user_id} | Update a user's information | Admin |
| DELETE | /users/{user_id} | Delete a user | Admin |

## 4. Service Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /services | Create a barangay service | Admin |
| GET | /services | Retrieve services with filtering and pagination | API Key |
| GET | /services/{service_id} | Retrieve a specific service | API Key |
| PUT | /services/{service_id} | Update a service | Admin |
| DELETE | /services/{service_id} | Delete a service | Admin |

## 5. Schedule Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /schedules | Create an official's schedule | Admin |
| GET | /schedules | Retrieve schedules with filters and pagination | Public |
| GET | /schedules/{schedule_id} | Retrieve a specific schedule | Public |
| PUT | /schedules/{schedule_id} | Update a schedule | Admin |
| DELETE | /schedules/{schedule_id} | Delete a schedule | Admin |

## 6. Appointment Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /appointments | Submit an appointment request | Authenticated Resident |
| GET | /appointments | Retrieve appointments based on user role | Authenticated |
| GET | /appointments/{appointment_id} | Retrieve an appointment | Owner or Admin |
| PUT | /appointments/{appointment_id} | Update appointment status or remarks | Admin |
| DELETE | /appointments/{appointment_id} | Delete an appointment | Admin |

## 7. Notification Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /notifications | Create a notification | Admin |
| GET | /notifications | Retrieve notifications | Owner or Admin |
| GET | /notifications/{notification_id} | Retrieve a specific notification | Owner or Admin |
| PUT | /notifications/{notification_id} | Update notification read status | Owner or Admin |
| DELETE | /notifications/{notification_id} | Delete a notification | Owner or Admin |

## 8. API Key Management Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | /api-keys | Generate an API Key | Admin |
| GET | /api-keys | Retrieve API Keys | Admin |
| GET | /api-keys/{api_key_id} | Retrieve a specific API Key | Admin |
| PUT | /api-keys/{api_key_id} | Update an API Key | Admin |
| DELETE | /api-keys/{api_key_id} | Delete an API Key | Admin |

## 9. Authentication and Authorization

The system uses multiple authentication mechanisms:

### JWT Bearer Authentication

Users log in through `/login`. The system verifies their credentials and returns a JWT access token.

Protected endpoints require the token in the HTTP Authorization header:

`Authorization: Bearer YOUR_ACCESS_TOKEN`

### API Key Authentication

Selected service endpoints require an API Key through the following HTTP header:

`X-API-Key: YOUR_API_KEY`

### Cookie-Based Session

Successful login also creates an HTTP-only `session_id` cookie. The `/session` endpoint checks the session against the database, while `/logout` deactivates it.

### Role-Based Access Control

The system has two primary roles:

- **Admin:** Manages users, services, schedules, appointments, notifications, and API keys.
- **Resident:** Registers, views available information, submits appointments, and accesses their own appointment and notification records.

## 10. Query and Path Parameters

The API uses path parameters to identify individual resources.

Example:

`GET /users/1`

The number `1` identifies the user record.

Query parameters support filtering and pagination.

Examples:

`GET /users?search=Jade`

`GET /users?skip=0&limit=10`

`GET /schedules?is_available=true`

## 11. HTTP Status Codes

| Status Code | Meaning | Example |
|---|---|---|
| 200 | OK | Successful retrieval or update |
| 201 | Created | Successful resource creation |
| 204 | No Content | Successful deletion, if used |
| 400 | Bad Request | Invalid operation |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource does not exist |
| 422 | Unprocessable Entity | Request validation failed |
| 500 | Internal Server Error | Unexpected server error |

The exact status code depends on the endpoint implementation and the result of the request.

## 12. API Testing

The API can be tested through FastAPI Swagger UI:

`http://127.0.0.1:8000/docs`

Swagger UI allows users to:

- View available API endpoints.
- Inspect request parameters and schemas.
- Submit API requests.
- Review response data and status codes.
- Test protected endpoints using authentication headers.

**Note:** This document describes the intended endpoint organization. Confirm each route's current access rules and response status against the implemented router code before the final technical defense.