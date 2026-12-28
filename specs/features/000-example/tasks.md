# Task List: Add a saved search

> Source plan: `plan.md`
>
> Status: not-started

## T001: Define saved-search storage

- **Priority:** P1
- **Requirements:** FR-001, FR-003, SEC-001
- **Depends on:** none
- **Description:** Create the private per-user saved-search record and persistence operations.
- **Implementation steps:**
  1. Define fields and ownership key.
  2. Implement create, list, and delete operations.
- **Tests:**
  - A user can only read their own records.
  - Deleting one record does not affect another.
- **Done when:**
  - Persistence operations pass integration tests and enforce ownership.

## T002: Implement validation

- **Priority:** P1
- **Requirements:** FR-004, FR-005
- **Depends on:** T001
- **Description:** Validate name length and uniqueness before creating a record.
- **Implementation steps:**
  1. Reject blank and over-length names.
  2. Reject duplicate names for the current user.
- **Tests:**
  - Blank name
  - 50-character name
  - 51-character name
  - Duplicate name
- **Done when:**
  - Invalid requests create no record and return field-specific or conflict feedback.

## T003: Implement save and apply behavior

- **Priority:** P1
- **Requirements:** FR-001, FR-002
- **Depends on:** T002
- **Description:** Capture, persist, list, and restore the exact search query and filters.
- **Implementation steps:**
  1. Implement save behavior.
  2. Implement apply behavior.
- **Tests:**
  - Query and all filter values survive save and apply.
  - Storage failure leaves existing state unchanged.
- **Done when:**
  - Save and apply pass integration and end-to-end tests.

## T004: Implement delete behavior

- **Priority:** P1
- **Requirements:** FR-003, SEC-001
- **Depends on:** T001
- **Description:** Allow an owner to remove a saved search.
- **Implementation steps:**
  1. Add owner authorization.
  2. Implement confirmed deletion.
- **Tests:**
  - Owner can delete.
  - Another user cannot delete.
  - Deleted item stays deleted after reload.
- **Done when:**
  - Delete behavior passes integration and end-to-end tests.
