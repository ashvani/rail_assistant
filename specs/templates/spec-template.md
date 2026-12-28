# Feature: [Name]

> Status: draft | approved | superseded
>
> Owner:
>
> Last updated:

## Summary

Describe the user or system problem in 2-4 sentences.

## Goals

- [Observable outcome]

## Non-goals

- [Explicitly excluded behavior or scope]

## Actors and users

| Actor | Need | Permissions or constraints |
|---|---|---|
| [Actor] | [Need] | [Constraint] |

## User/system scenarios

### US-001: [Scenario name]

- **Given:** [Initial state]
- **When:** [Action or event]
- **Then:** [Observable result]

## Functional requirements

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| FR-001 | [Testable statement] | [Measurable outcome] | must | should | could |

## Non-functional requirements

| ID | Requirement | Acceptance criteria | Priority |
|---|---|---|---|
| NFR-001 | [Performance, reliability, accessibility, compatibility, or cost requirement] | [Metric and measurement method] | must | should | could |

## Security and privacy requirements

| ID | Requirement | Acceptance criteria |
|---|---|---|
| SEC-001 | [Authorization, validation, privacy, or audit requirement] | [Verification method] |

## Data contract

Describe entities and fields only when they are essential to the behavior.

| Entity or field | Type | Required | Validation and meaning |
|---|---|---|---|
| [Name] | [Type] | yes | no | [Rules] |

## External interfaces

| Interface | Trigger or endpoint | Input | Output | Failure behavior |
|---|---|---|---|---|
| [Interface] | [Trigger] | [Input] | [Output] | [Failure] |

## State and lifecycle

Define relevant states and valid transitions.

```text
[State A] -> [State B]: [event]
[State B] -> [State C]: [event]
```

## Edge cases and error behavior

| Case | Expected behavior | Related requirement |
|---|---|---|
| [Unusual or invalid case] | [Result] | [FR/NFR/SEC ID] |

## Assumptions

- [Assumption that may need revisiting]

## Dependencies

- [Internal or external dependency]

## Open questions

| ID | Question | Impact | Owner | Resolution |
|---|---|---|---|---|
| Q-001 | [Decision needed] | [Affected requirements or schedule] | [Owner] | [Answer or "open"] |

## Acceptance summary

List the minimum evidence required to approve the feature.

- [ ] [Test or review outcome]
- [ ] [Test or review outcome]
