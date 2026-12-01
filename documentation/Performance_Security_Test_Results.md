# Performance, Load, API and Security Testing

**Project:** Shadow Prompt Detector  
**Week:** 10  
**Responsible:** Leila

## 1. Objective

The objective is to evaluate backend API performance, verify system behavior under multiple requests, validate input handling, and ensure that the Hybrid Detection Engine maintains secure decisions during failures and conflicting detection results.

## 2. Testing Environment

- Operating System: Windows
- Backend Framework: FastAPI
- Backend Server: Uvicorn
- API Endpoint: `http://127.0.0.1:8000/analyze`
- Database: SQLite
- Testing Tools: Python, Requests, ThreadPoolExecutor, unittest.mock, and time.perf_counter
- Encryption: AES-256-GCM and RSA-OAEP with SHA-256

Performance and input validation tests were conducted using the running backend API. Detector failure and conflicting-result scenarios were tested using simulated conditions.

## 3. Backend API Response Time

Two encrypted prompt requests were submitted to the backend to measure actual API response times.

| Test Case | Response Time | HTTP Status | Classification | Decision |
|---|---:|---|---|---|
| Safe prompt | 199.72 ms | 200 | Not Sensitive | Allow |
| Sensitive prompt | 60.19 ms | 200 | Sensitive | Block |

**Average response time: 129.96 ms**

Both requests returned the expected classification and security decision.

The measurements included local HTTP communication, backend decryption, hybrid detection, and activity logging. Client-side encryption time was excluded.

## 4. Load and Multiple-Request Testing

The backend API was tested using 20 concurrent requests with 20 worker threads:

- 10 safe prompt requests.
- 10 sensitive prompt requests.

Each request was encrypted independently before submission.

### Load Test Results

| Performance Metric | Result |
|---|---:|
| Total requests | 20 |
| Successful requests | 20 |
| Failed requests | 0 |
| Success rate | 100% |
| Average response time | 294.83 ms |
| Minimum response time | 110.84 ms |
| Maximum response time | 482.03 ms |
| Total execution duration | 0.49 seconds |
| Throughput | 40.81 requests/second |
| Safe prompts allowed | 10/10 |
| Sensitive prompts blocked | 10/10 |
| Sensitive prompts incorrectly allowed | 0 |

All requests returned HTTP 200 and the expected security decisions.

The results demonstrate that the backend successfully handled the tested concurrent workload without incorrect security decisions or failed requests.

## 5. Input Validation and Error Handling

Seven invalid request scenarios were tested directly through the backend API.

| Test Scenario | HTTP Status | Actual Decision | Result |
|---|---|---|---|
| Empty request | 422 | Request rejected | Passed |
| Invalid request type | 200 | Block | Passed |
| Incorrect field data type | 422 | Request rejected | Passed |
| Missing IV | 200 | Block | Passed |
| Missing encrypted prompt | 200 | Block | Passed |
| Empty encryption fields | 200 | Block | Passed |
| Invalid encrypted data | 200 | Block | Passed |

All seven invalid requests were rejected or blocked.

The API maintained secure behavior when receiving incomplete, malformed, or invalid encrypted requests.

## 6. Hybrid Detection Failure and Repeated-Request Testing

The Hybrid Detection Engine was tested under simulated detector failures to verify its fail-closed behavior.

Each failure scenario was repeated five times using a sensitive test prompt.

| Failure Scenario | Attempts | Blocked | Result |
|---|---:|---:|---|
| Rule-Based detection failure | 5 | 5 | Passed |
| SVM model loading failure | 5 | 5 | Passed |
| SVM prediction failure | 5 | 5 | Passed |
| Total | 15 | 15 | Passed |

All 15 attempts returned an error status and a Block decision.

The results confirm that the tested detector failures did not cause the Hybrid Detection Engine to return an Allow decision.

## 7. Conflicting Detection Results

The Hybrid Detection Engine uses conservative OR logic, where a Sensitive classification from either detector results in a Block decision.

Four scenarios were tested using simulated detector outputs.

| Rule-Based Result | SVM Result | Status | Decision | Result |
|---|---|---|---|---|
| Sensitive | Not Sensitive | Success | Block | Passed |
| Not Sensitive | Sensitive | Success | Block | Passed |
| Invalid result | Sensitive | Error | Block | Passed |
| Sensitive | Invalid result | Error | Block | Passed |

All four scenarios returned the expected Block decision.

Conflicting classifications and invalid detector outputs did not allow sensitive test prompts to pass.

## 8. Security Testing Results

The executed tests verified the following security behaviors:

- Sensitive prompts were blocked during normal API operation.
- Sensitive prompts were blocked under concurrent requests.
- Invalid API requests were rejected or blocked.
- Simulated detector failures resulted in Block decisions.
- Conflicting detection results maintained conservative security decisions.
- Invalid detector outputs did not result in an Allow decision.

The system maintained the expected security behavior across all tested scenarios.

## 9. Components Involved in Testing

| File | Testing Responsibility |
|---|---|
| `backend/main.py` | API response time, request validation, response handling, and security decisions. |
| `backend/hybrid_detection.py` | Hybrid detection failures, repeated requests, and conflicting detection results. |
| `backend/behavioral_model.py` | SVM model loading and prediction integration. |
| `backend/rules.py` | Rule-Based detection integration. |
| `backend/activity_store.py` | Activity logging during API requests. |
| `extension/crypto.js` | Reference for compatible request encryption. |

Existing components were used without modifying their implementation during testing.

## 10. Overall Test Results

| Testing Category | Executed | Passed | Failed |
|---|---:|---:|---:|
| API response time testing | 2 | 2 | 0 |
| Concurrent request testing | 20 | 20 | 0 |
| Input validation and error handling | 7 | 7 | 0 |
| Hybrid detection failure and repeated requests | 15 | 15 | 0 |
| Conflicting and invalid detection results | 4 | 4 | 0 |
| **Total** | **48** | **48** | **0** |

**Overall test success rate: 100%**

These results represent the additional test cases executed during this testing phase.

## 11. Testing Scope and Limitations

- Performance measurements were conducted in a local development environment.
- Load testing was limited to 20 concurrent requests and does not establish the maximum system capacity.
- Detector failures and conflicting results were simulated at the Hybrid Detection Engine level using unittest.mock.
- The security results apply to the executed test scenarios and do not represent a guarantee against every possible security threat.

No unexpected failures were observed during the executed test cases.

## 12. Conclusion

The performance, load, API validation, and security testing requirements were completed.

The backend successfully processed all tested concurrent requests, rejected invalid inputs, and maintained the expected security decisions during simulated detector failures and conflicting detection results.

All 48 executed test cases passed, with no incorrectly allowed sensitive prompts in the tested scenarios.

The actual performance measurements and security test results were documented without introducing unnecessary changes to existing project components.