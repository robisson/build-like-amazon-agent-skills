# Tasks: completion checklist

The Completion Checklist is ticked after the build, so its open boxes are not open tasks.
Everything else is checked as usual wherever it was appended: a task named inside the
list, a task section right after it, and a phase of review fixes at the end.

- [x] **Task 1.1** Scaffold

## Completion Checklist

- [ ] Feature deployed and validated in production

### Later

- [ ] Feature flag removed
- [ ] **Task 2.1** Appended inside the checklist

### Task 2.2: Appended after the checklist

- [ ] Step of an appended task

## Phase 2: Review Fixes

- [ ] Fix without a task id

```json
{ "tasks": { "1.1": { "depends_on": [], "wave": 1, "size": "S" },
             "2.1": { "depends_on": ["1.1"], "wave": 2, "size": "S" },
             "2.2": { "depends_on": ["1.1"], "wave": 2, "size": "S" } } }
```
