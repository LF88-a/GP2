# Logging Structure

## Purpose

The Activity Logging Structure records user activities related to prompt analysis and detection.

## Activity Log Fields

| Field | Description |
|---|---|
| log_id | Unique identifier for each log |
| user_id | Identifies the user who performed the activity |
| timestamp | Date and time of the activity |
| action | Activity performed by the user |
| classification | Detection result such as Safe or Suspicious |
| status | Final action such as Allowed or Blocked |

## Example Log

| Field | Example |
|---|---|
| log_id | L001 |
| user_id | U001 |
| timestamp | 2026-09-26 10:30 |
| action | Prompt Analysis |
| classification | Suspicious |
| status | Blocked |

## Logging Flow

User Activity
→ Prompt Analysis
→ Detection Result
→ Activity Log
→ Admin Dashboard