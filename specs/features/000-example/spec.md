# Feature: Add a saved search

> Status: approved
>
> Owner: Example
>
> Last updated: 2026-12-27

## Summary

An authenticated user needs to save a search query and reuse it later without
retyping the same filters.

## Goals

- Let a user save a named search.
- Let the user apply a saved search to the current search view.

## Non-goals

- Sharing saved searches with other users.
- Adding saved-search folders or tags.
- Synchronizing saved searches across devices in this example.

## Actors and users

| Actor | Need | Permissions or constraints |
|---|---|---|
| Authenticated user | Reuse frequently used filters | Can manage only their own saved searches |

## User/system scenarios

### US-001: Save a search

- **Given:** A user has entered a query and at least one filter.
- **When:** The user names and saves the search.
- **Then:** The search appears in the saved-search list.

### US-002: Apply a saved search

- **Given:** The user has a saved search.
- **When:** The user selects it.
- **Then:** The query and filters are restored.

### US-003: Reject an invalid name

- **Given:** A user attempts to save a search.
- **When:** The name is blank or longer than 50 characters.
- **Then:** Saving is rejected and a clear validation message is shown.

## Functional requirements

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| FR-001 | A user can save a named search containing the current query and filters. | The saved item appears immediately and contains the exact submitted query and filter values. | must |
| FR-002 | A user can apply a saved search. | Selecting a saved search restores all saved query and filter values. | must |
| FR-003 | A user can delete a saved search. | The saved item is removed after confirmation and is absent after reload. | must |
| FR-004 | Names must contain 1-50 characters. | Blank names and names above 50 characters are rejected with field-specific feedback. | must |
| FR-005 | Duplicate names are rejected for the same user. | A second save using an existing name is rejected without changing the original item. | must |

## Non-functional requirements

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| NFR-001 | Saved-search operations must return feedback within 2 seconds for 95 percent of requests. | Measured from the client action to a completed response under the documented test load. | should |

## Security and privacy requirements

| ID | Requirement | Acceptance criteria |
|---|---|---|
| SEC-001 | Users cannot view or modify another user's saved searches. | Authorization tests cover list, apply, and delete operations across two users. |

## Data contract

| Entity or field | Type | Required | Validation and meaning |
|---|---|---|---|
| name | string | yes | 1-50 characters and unique per user |
| query | string | no | Exact submitted search text |
| filters | object | no | Serializable key-value representation of current filters |

## External interfaces

| Interface | Trigger or endpoint | Input | Output | Failure behavior |
|---|---|---|---|---|
| Saved-search service | save, list, apply, delete actions | Name, query, and filters | Updated saved-search state | Preserve existing state and return an actionable error |

## Edge cases and error behavior

| Case | Expected behavior | Related requirement |
|---|---|---|
| Name is blank | Reject without creating an item | FR-004 |
| Name exceeds 50 characters | Reject without creating an item | FR-004 |
| Duplicate name | Return a conflict and keep the original item unchanged | FR-005 |
| Saved item belongs to another user | Deny the operation | SEC-001 |
| Storage operation fails | Preserve existing state and expose a retryable failure | NFR-001 |

## Assumptions

- Searches are private to the authenticated user.
- The implementation will retain only one exact copy of each submitted filter set.

## Dependencies

- Existing authentication context.
- Existing search query and filter state.

## Open questions

| ID | Question | Impact | Owner | Resolution |
|---|---|---|---|---|
| Q-001 | How is a user notified after a save or delete failure? | FR-003 and user experience | Product | Open |

## Acceptance summary

- [ ] Saving, applying, and deleting work across the saved-search lifecycle.
- [ ] Invalid names and duplicate names are rejected.
- [ ] Cross-user access is denied.
