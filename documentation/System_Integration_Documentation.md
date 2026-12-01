# Shadow Prompt Detector – System Integration Documentation

## 1. Overview

This document describes the system integration, database management, administrator registration and authentication, user ID generation, activity logging, reporting, and end-to-end testing implemented for the Shadow Prompt Detector project.

The integration connects the browser extension, backend detection system, database, and administrator dashboard to provide a unified security workflow.

## 2. Database Integration

SQLite is used to manage administrator accounts, user identifiers, and activity logs.

The database supports:

- Administrator account registration and storage.
- Secure password hashing.
- Unique usernames and email addresses.
- User identification and activity tracking.
- Storage of detection classifications and security decisions.

Activity records include the user ID, timestamp, event type, classification, and security decision.

## 3. Administrator Registration and Authentication

A standalone administrator registration page was implemented and integrated with the administrator login page.

The login page includes a **Register New Admin** button that allows new administrators to access the registration page.

The registration form includes five fields:

- Full Name
- Email Address
- Username
- Password
- Confirm Password

The registration and authentication system supports:

- Required field validation.
- Email address validation.
- Minimum password length of 12 characters.
- Password confirmation validation.
- Duplicate username and email prevention.
- Secure password hashing.
- Administrator account storage in the database.
- JWT-based authentication.
- Protected dashboard and reporting API endpoints.

### Administrator Workflow

1. The administrator opens the login page.
2. A new administrator selects Register New Admin.
3. The administrator completes the registration form.
4. The backend validates and stores the new account.
5. After successful registration, the administrator is redirected to the login page.
6. The administrator signs in using the registered username and password.
7. Successful authentication redirects the administrator to the dashboard.

Administrator registration is publicly accessible in the current implementation. Regular extension users are not required to register or log in.

## 4. User ID Generation and Tracking

A user identification mechanism was implemented to associate security analysis events with individual browser extension installations.

The browser extension automatically generates a unique identifier using UUID and stores it locally through Chrome Storage.

The user identification workflow includes:

- Automatic generation of a unique user ID.
- Persistent local storage of the generated identifier.
- Reuse of the same identifier across analysis requests.
- Transmission of the user ID to the backend.
- Registration of the identifier in the database.
- Association of activity records with the corresponding user ID.
- Display of user IDs in administrator activity records and CSV exports.

This mechanism enables consistent activity tracking without requiring regular users to create accounts or log in. The identifier is used for activity tracking rather than user authentication.

## 5. Activity Logging

The backend records analysis events and security decisions in the database.

Supported event types include:

- `prompt`
- `file`
- `prompt_with_file`

The activity logging mechanism stores detection metadata rather than raw prompt text or file contents in the activity database.

Logged security decisions are consistent with the final decisions returned by the backend API.

## 6. Administrator Dashboard and Reporting

The administrator dashboard is integrated with the backend and database.

Its functionality includes:

- Displaying recorded user activities.
- Displaying user IDs and activity timestamps.
- Viewing detection classifications and security decisions.
- Displaying activity statistics.
- Retrieving activity reports through a protected API.
- Exporting displayed dashboard activity records in CSV format.

Dashboard data and reporting endpoints require administrator authentication.

## 7. Browser Extension Integration

The browser extension communicates with the backend to analyze encrypted prompts and files.

Three analysis scenarios are supported:

1. Prompt-only analysis.
2. File-only analysis.
3. Combined prompt and file analysis.

The extension processes the backend security decision before permitting message submission.

- **Allow:** The original content is approved for submission.
- **Block:** Message submission is prevented, and a warning is displayed.

For combined analysis, sensitive information detected in either the prompt or the file results in blocking the message.

## 8. API Response Contracts

The backend provides a consistent response structure containing:

- Status
- Request type
- Classification
- Security decision
- Detection results

The browser extension checks the response status and security decision before allowing message submission.

Unsuccessful analysis responses result in a Block decision.

## 9. Error Handling and Recovery

The system implements fail-closed behavior for unsuccessful security analysis.

When the backend is unavailable, the browser extension prevents message submission, displays an error message, and preserves the original text.

After the backend service is restored, the user can retry the analysis and submit approved content.

## 10. End-to-End and Integration Testing

The following scenarios were tested successfully:

| Test Scenario | Expected Result | Test Status |
|---|---|---|
| Safe prompt | Allow | Passed |
| Sensitive prompt | Block | Passed |
| Safe file | Allow | Passed |
| Sensitive file | Block | Passed |
| Safe prompt and safe file | Allow | Passed |
| Safe prompt and sensitive file | Block | Passed |
| Sensitive prompt and safe file | Block | Passed |
| New administrator registration | Account created successfully | Passed |
| Duplicate administrator account | Registration rejected | Passed |
| Invalid registration information | Registration rejected | Passed |
| Administrator login | Successful authentication | Passed |
| Unauthorized dashboard API access | Access denied | Passed |
| Unauthorized reporting API access | Access denied | Passed |
| Activity logging | Record stored successfully | Passed |
| User ID generation | Unique identifier generated | Passed |
| User ID persistence | Consistent user ID | Passed |
| User ID and activity association | Correct activity tracking | Passed |
| Report retrieval | Successful retrieval | Passed |
| CSV export | Successful export | Passed |
| Backend unavailable | Message submission blocked | Passed |
| Backend recovery | Approved submission restored | Passed |

## 11. Automated Testing

The selected backend automated test suite completed successfully with 48 passing tests.

The test execution covered administrator registration, authentication, API responses, detection integration, and error handling.

Two test files were excluded from this automated test run:

- `test_behavioral_features.py`
- `hybrid_integration_test.py`

The hybrid integration script was executed separately.

## 12. Conclusion

The system integration successfully connects the browser extension, backend detection system, database, administrator registration and authentication, user ID tracking, dashboard, and reporting functionality.

The completed integration tests demonstrate successful security decision handling, administrator account management, consistent user identification, activity tracking, protected administrator API access, and fail-closed behavior during backend service interruptions.

## 13. Database and Report Failure Testing

Additional integration tests were performed to verify system behavior during database failures, data retrieval failures, and report generation failures.

The tests used simulated errors through Python's `unittest.mock` without modifying or deleting actual database records.

| Test Scenario | Actual Result | Status |
|---|---|---|
| Database logging failure during unsuccessful analysis | The system handled the error and maintained the Block decision. | Passed |
| Database logging failure during successful analysis | The system handled the error and maintained the Allow decision. | Passed |
| Dashboard data retrieval failure | HTTP 500 Internal Server Error was returned. | Passed |
| Report generation with no activity records | A successful report containing zero records was returned with the message "No activity logs found". | Passed |
| Report generation failure | HTTP 500 Internal Server Error was returned without exposing database error details in the API response. | Passed |

## 14. Integrated Files and Components

The following files were involved in the system integration:

| File | Responsibility |
|---|---|
| `backend/main.py` | API integration, administrative endpoints, detection responses, and error handling. |
| `backend/activity_store.py` | Database initialization, user identity association, activity storage, and data retrieval. |
| `backend/admin_auth.py` | Administrator registration, authentication, and authorization. |
| `backend/reports.py` | Report generation using actual database records. |
| `backend/login.html` | Administrator login interface and registration navigation. |
| `backend/admin_registration.html` | Administrator registration interface. |
| `backend/dashboard.html` | Dashboard data visualization and CSV export. |
| `extension/background.js` | Persistent user ID generation and backend communication. |
| `extension/content.js` | Prompt and file analysis integration and enforcement of Allow and Block decisions. |
| `extension/manifest.json` | Browser extension configuration and storage permission. |
| `backend/test_admin_registration.py` | Administrator registration, authentication, and authorization testing. |

## 15. Remaining Issues and Current Limitations

The following observations were identified during integration testing:

- If database logging fails, the detection process continues and maintains its original security decision. However, the corresponding activity record is not saved.
- Dashboard data retrieval failures and report generation failures return a generic HTTP 500 response. Custom error responses may be considered as a future improvement.
- Administrator registration is currently open. Additional registration access restrictions should be considered before public deployment.