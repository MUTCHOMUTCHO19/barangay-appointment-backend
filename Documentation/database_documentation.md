# BARANGAY APPOINTMENT SYSTEM
# DATABASE DOCUMENTATION

## 1. Database Overview

**Database Name:** barangay_appointment

**Database Management System:** MariaDB

**ORM:** SQLAlchemy

The Barangay Appointment System uses a relational database consisting of seven interconnected tables. These tables store user accounts, barangay services, official schedules, appointments, notifications, API keys, and user sessions.

## 2. Database Tables

### 2.1 users

**Purpose:** Stores administrator and resident account information.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| full_name | VARCHAR(100) | User's full name |
| email | VARCHAR(100) | Unique email address |
| password_hash | VARCHAR(255) | Hashed password |
| role | VARCHAR(20) | User role |
| is_active | BOOLEAN | Account status |
| created_at | DATETIME | Account creation date |

### 2.2 services

**Purpose:** Stores the barangay services available for appointments.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| name | VARCHAR(100) | Unique service name |
| description | VARCHAR(500) | Service description |
| is_active | BOOLEAN | Service availability |
| created_at | DATETIME | Creation date |

### 2.3 schedules

**Purpose:** Stores appointment schedules managed by barangay officials.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| official_id | INT | Foreign key referencing users.id |
| schedule_date | DATE | Schedule date |
| start_time | TIME | Starting time |
| end_time | TIME | Ending time |
| max_appointments | INT | Maximum appointment capacity |
| is_available | BOOLEAN | Schedule availability |

### 2.4 appointments

**Purpose:** Stores appointment requests submitted by residents.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| resident_id | INT | Foreign key referencing users.id |
| service_id | INT | Foreign key referencing services.id |
| schedule_id | INT | Foreign key referencing schedules.id |
| status | VARCHAR(20) | Appointment status |
| remarks | VARCHAR(500) | Additional information |
| created_at | DATETIME | Creation date |
| updated_at | DATETIME | Last update date |

### 2.5 notifications

**Purpose:** Stores notifications associated with users and appointments.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| user_id | INT | Foreign key referencing users.id |
| appointment_id | INT | Optional foreign key referencing appointments.id |
| message | VARCHAR(500) | Notification message |
| is_read | BOOLEAN | Read status |
| created_at | DATETIME | Creation date |

### 2.6 api_keys

**Purpose:** Stores API Key information used for protected API operations.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| user_id | INT | Foreign key referencing users.id |
| key_name | VARCHAR(100) | API Key name |
| key_hash | VARCHAR(255) | Hashed API Key |
| is_active | BOOLEAN | API Key status |
| created_at | DATETIME | Creation date |

### 2.7 user_sessions

**Purpose:** Stores database-backed session information for authenticated users.

| Column | Data Type | Description |
|---|---|---|
| id | INT | Primary key |
| user_id | INT | Foreign key referencing users.id |
| session_token_hash | VARCHAR(255) | Hashed session token |
| expires_at | DATETIME | Session expiration |
| is_active | BOOLEAN | Session status |
| created_at | DATETIME | Creation date |

## 3. Table Relationships

The database contains the following foreign-key relationships:

| Parent Table | Child Table | Relationship |
|---|---|---|
| users | schedules | One-to-Many |
| users | appointments | One-to-Many |
| services | appointments | One-to-Many |
| schedules | appointments | One-to-Many |
| users | notifications | One-to-Many |
| appointments | notifications | One-to-Many, optional appointment reference |
| users | api_keys | One-to-Many |
| users | user_sessions | One-to-Many |

## 4. Primary Keys and Foreign Keys

### Primary Keys

Each table has an `id` column that uniquely identifies its records.

### Foreign Keys

Foreign keys maintain relationships between related records and help preserve database referential integrity.

Examples:

- `schedules.official_id` references `users.id`.
- `appointments.resident_id` references `users.id`.
- `appointments.service_id` references `services.id`.
- `appointments.schedule_id` references `schedules.id`.

## 5. Database Integrity

The system uses primary keys, unique constraints, and foreign keys to organize and protect related records.

Passwords, API keys, and session tokens are stored as hashes rather than storing their original secret values.

## 6. Database Summary

| Item | Total |
|---|---:|
| Main database tables | 7 |
| Primary keys | 7 |
| Foreign-key columns | 8 |
| Junction tables | 0 |

The database supports the system's user management, service management, scheduling, appointment processing, notification, API Key, and session management modules.