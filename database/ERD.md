# User Identity & Database ERD

## Database Relationship

```mermaid
erDiagram
    USERS ||--o{ ACTIVITY_LOGS : "has"

    USERS {
        VARCHAR(50) user_id PK
        VARCHAR(100) username
        VARCHAR(150) email
        VARCHAR(50) role
    }

    ACTIVITY_LOGS {
        INT log_id PK
        VARCHAR(50) user_id FK
        DATETIME timestamp
        VARCHAR(100) action
        VARCHAR(50) classification
        VARCHAR(50) status
    }
```

## Relationship Description

One user can have multiple activity logs.

The `user_id` in `ACTIVITY_LOGS` is a foreign key
that references the `user_id` in `USERS`.