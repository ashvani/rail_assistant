# Implementation Plan: [Name]

> Source specification: `../spec.md`
>
> Status: draft | approved

## Requirement traceability

| Requirement | Plan component | Verification |
|---|---|---|
| FR-001 | [Component or behavior] | [Test] |

## Technical context

- **Runtime and language:**
- **Framework:**
- **Data store:**
- **External services:**
- **Target environment:**

## Architecture summary

Describe the implementation at a level that explains boundaries and data flow.

```text
[Actor] -> [Entry point] -> [Domain/service] -> [Data/external service]
```

## Components

| Component | Responsibility | Inputs | Outputs | Requirements |
|---|---|---|---|---|
| [Component] | [Purpose] | [Inputs] | [Outputs] | [IDs] |

## Data and state design

Document only decisions required to implement the specification.

| Field or state | Storage or representation | Validation | Migration |
|---|---|---|---|
| [Name] | [Location/type] | [Rules] | [Needed change] |

## API or interface changes

| Interface | Change | Compatibility behavior |
|---|---|---|
| [Endpoint/function/event] | [Change] | [Breaking/non-breaking behavior] |

## Error handling

| Failure | Detection | User/system response | Recovery |
|---|---|---|---|
| [Failure] | [Condition] | [Response] | [Retry or fallback] |

## Security and privacy design

- Authentication:
- Authorization:
- Sensitive data:
- Audit/logging:
- Threat or abuse cases:

## Testing strategy

| Level | Scope | Requirements covered | Validation command |
|---|---|---|---|
| Unit | [Scope] | [IDs] | [Command] |
| Integration | [Scope] | [IDs] | [Command] |
| End-to-end | [Scope] | [IDs] | [Command] |

## Alternatives considered

| Option | Benefit | Cost or risk | Decision |
|---|---|---|---|
| [Alternative] | [Benefit] | [Risk] | selected | rejected |

## Implementation risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| [Risk] | low | medium | high | [Impact] | [Action] |

## Deployment and operations

- Configuration:
- Rollout:
- Rollback:
- Monitoring:
- Backups or migration recovery:

## Completion criteria

- [ ] Every must requirement is implemented and traced.
- [ ] Tests cover success, failure, and edge scenarios.
- [ ] Security and privacy risks are addressed.
- [ ] Documentation is updated.
