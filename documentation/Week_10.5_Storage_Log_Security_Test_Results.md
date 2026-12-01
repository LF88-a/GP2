
# Week 10.5 – Storage, Log/Report Security Testing and Documentation

## 1. Objective

The objective of this task is to test the security of stored data, activity logs, and administrative reports. The testing focuses on verifying that sensitive information is not unnecessarily exposed, administrative endpoints are protected through authentication, and activity logs record relevant system events correctly.

## 2. Test Cases and Results

| Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|
| Admin Password Storage | Passwords must be stored as hashed values | Stored password hash was verified successfully and was not stored as plain text | PASS |
| Admin Registration | Invalid passwords must be rejected | Short passwords and password mismatches were rejected | PASS |
| Duplicate Admin Account | Duplicate usernames and emails must be rejected | Duplicate registration attempts were rejected | PASS |
| Admin Authentication | Registered administrators must be able to log in | Login returned HTTP 200 and an access token | PASS |
| Dashboard Access Protection | Unauthorized users must not access dashboard logs | Requests without an authentication token returned HTTP 401 | PASS |
| Invalid Token | Invalid authentication tokens must be rejected | Invalid token returned HTTP 401 | PASS |
| Authorized Report Access | Authenticated administrators must access reports | Reports endpoint returned HTTP 200 with success status and 54 activity records | PASS |
| Unauthorized Report Access | Reports must not be accessible without authentication | Request without a token returned HTTP 401 | PASS |
| Activity Logging | Relevant activity information must be recorded | Activity logs were stored in the SQLite database | PASS |
| Sensitive Prompt Exposure | Sensitive prompt content must not be unnecessarily stored in activity logs | Checked 54 records; all returned empty details values | PASS |
| Hybrid Detection Error Handling | Detection errors must result in a Block decision | Error-handling implementation was inspected and uses Block as the fail-safe decision | VERIFIED BY CODE REVIEW |
| Database File Permissions | Database access permissions must be inspected | Windows permissions were inspected using icacls | VERIFIED BY PERMISSION INSPECTION |

## 3. Security Implementation

The following security mechanisms were reviewed:

- Admin passwords are hashed before being stored in the SQLite database.
- JWT authentication is used to protect administrative endpoints.
- The `require_admin` dependency verifies administrator access.
- Admin dashboard and report endpoints require authentication.
- Activity logs record event type, timestamp, classification, action, and user ID.
- Sensitive prompt content is not explicitly passed to the activity logging function.
- Hybrid Detection errors are handled using a fail-safe Block decision.
- SQLite is used to store administrator accounts and activity logs.

## 4. Database and Log Security Verification

The activity database was inspected using the project's activity logging functions.

The verification returned:

- Total activity records checked: 54
- Records with non-empty details values: 0

This confirms that the inspected activity records did not contain additional details in the `details` field.

The database file permissions were also inspected using the Windows `icacls` command.

The following accounts had Full Control permissions:

- NT AUTHORITY\SYSTEM
- BUILTIN\Administrators
- LENOVO1\LENOVO

These permissions were inspected but access by a separate unauthorized Windows user was not independently tested.

## 5. Overall Test Results

The complete project test suite was executed using:

`pytest -q`

Actual results:

- Total tests passed: 114
- Failed tests: 0
- Errors: 0
- Warnings: 1

The warning was a Starlette deprecation warning related to the AnyIO BlockingPortal API. It did not affect test execution.

## 6. Identified Issues and Limitations

- One Starlette deprecation warning appeared during automated testing.
- Direct database access by a separate unauthorized Windows user was not independently tested.
- Database permissions were inspected but were not modified.
- Sensitive prompt exposure was checked through the inspected activity log records and logging implementation.

## 7. Conclusion

The storage, activity logging, and administrative report security checks were successfully completed.

The automated tests confirmed successful administrator authentication, password hashing, access restrictions, and report protection.

The inspection of activity logs also confirmed that the 54 checked records contained no additional details in the `details` field.

The complete project test suite passed with 114 tests and no failures.

Based on the performed tests and code reviews, the tested Week 10.5 requirements were successfully completed, with the identified filesystem access limitation documented for future improvement.
