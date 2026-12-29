# Tasks: letter suffix

A task split during a build keeps its number and gains a letter. `1.1b` is a task of its
own, so its state must not be read as the state of `1.1`: here `1.1` is done and `1.1b`
is blocked, and `2.1`, which is done, stands on `1.1b`.

### Task 1.1: Scaffold

- [x] Create the module

### Task 1.1b: Second half of the scaffold

- [!] Create the client: blocked — upstream schema not published

## Phase 2

- [x] **Task 2.1** Use the client

```json
{
  "tasks": {
    "1.1": { "depends_on": [], "wave": 1, "size": "S" },
    "1.1b": { "depends_on": ["1.1"], "wave": 2, "size": "S" },
    "2.1": { "depends_on": ["1.1b"], "wave": 3, "size": "S" }
  }
}
```
