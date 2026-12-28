# Specification Guide

Use this workflow for each feature or change.

## 1. Specify

Copy `templates/spec-template.md` to:

```text
specs/features/<number>-<feature-name>/spec.md
```

A good specification:

- describes the problem and intended user outcome;
- assigns stable IDs to requirements;
- defines actors, inputs, outputs, and failure behavior;
- includes acceptance scenarios;
- leaves technology decisions out unless they are required constraints;
- identifies assumptions, dependencies, and open questions.

## 2. Plan

Copy `templates/plan-template.md` to the feature folder as `plan.md`.

The plan translates requirements into architecture and implementation decisions.
Include alternatives only when they materially affect risk or reversibility.

## 3. Task

Copy `templates/tasks-template.md` to the feature folder as `tasks.md`.

Tasks must be:

- small enough to implement and verify independently;
- ordered by dependency;
- traceable to requirement IDs;
- paired with the tests needed for validation.

## 4. Verify

Use `checklists/requirements.md` before implementation and
`checklists/implementation.md` before completion.

## Requirement conventions

Use stable IDs in this form:

- `FR-001`: functional requirement
- `NFR-001`: non-functional requirement
- `SEC-001`: security requirement
- `API-001`: API contract requirement
- `UX-001`: user experience requirement

Keep IDs unchanged during implementation. If a requirement is split or replaced,
reference the original ID and explain the change.
