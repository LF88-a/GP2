
# Week 10.5 – Storage, Log/Report Security Testing

## 1. Objective

The objective of this task is to test the security of stored data, activity logs, and reports, and verify that unauthorized users cannot access protected administrative information.

## 2. Test Cases and Results

| Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|
| Admin password storage | Passwords must be stored as hashed values | Password hash verified successfully | PASS |
| Admin registration | Invalid passwords must be rejected | Short passwords and password mismatches were rejected | PASS |
| Duplicate admin account | Duplicate usernames and emails must be rejected | Duplicate registration was rejected | PASS |
| Admin authentication | Registered admins must be able to log in | Admin login returned an access token | PASS |
| Dashboard access | Unauthorized users must not access dashboard logs | Requests without a token returned 401 | PASS |
| Invalid token | Invalid tokens must be rejected | Invalid token returned 401 | PASS |
| Activity logging | Relevant activity information must be recorded | Activity logging implementation inspected | VERIFIED BY CODE REVIEW |
| Report access | Reports must require admin authentication | Admin reports endpoint uses require_admin | VERIFIED BY CODE REVIEW |

## 3. Security Implementation

- Admin passwords are hashed before database storage.
- JWT authentication is used to protect administrative endpoints.
- Admin dashboard and report endpoints require authentication.
- Activity logs store classification, action, event type, timestamp, and user ID.
- Sensitive prompt content is not explicitly passed to the activity logging function.

## 4. Overall Test Results

- Full project test suite: 114 passed.
- Admin registration tests: 10 passed.
- Main API and error handling tests: 6 passed.
- Model logging tests: 4 passed.

## 5. Identified Issues

One Starlette deprecation warning appeared during testing. It did not cause test failures.

Direct database file permissions and unauthorized direct filesystem access were not separately tested.

## 6. Conclusion

The implemented storage, logging, and administrative access controls were reviewed and tested through the available automated tests.

The results support the successful completion of the tested Week 10.5 security requirements. Additional filesystem permission testing may be performed to strengthen the security evaluation.
