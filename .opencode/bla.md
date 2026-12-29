# Build Like Amazon in OpenCode

The commands, skills and personas are written for any harness. In OpenCode, read their words this way:

| The library says | In OpenCode |
|---|---|
| `AskUserQuestion` | The `question` tool. |
| Dispatch `agents/<persona>.md` as a sub-agent | The `subagent` tool with the agent `<persona>`. It can edit only the one report its IO contract names. |
| Load a persona, or activate it in this context | Read `agents/<persona>.md` and apply it here, with no dispatch. |
| One sub-agent per task of a wave | One `subagent` call per task with the agent `general`, all in the same turn. |
| Wait for the wave to complete | Sub-agents run in the background and each one reports back in a message. End the turn, and close the wave only after every task has reported. |
| Plugin root | The root of this repository. |

## When you change this repository

This repository is the library itself. Use the commands and personas as the text you maintain; run a phase such as
`/build` here only when the user asks for it.

- Read `CONTRIBUTING.md` → *Pull Request Process* before the first edit. Its checklist is the definition of done.
- Edit a command in `.claude/commands/` and copy the change into its two mirrors, `.gemini/commands/` and
  `harness/kiro/skills/bla/references/`. OpenCode reads the `.claude/commands/` file itself and needs no copy.
- Give a new, renamed or removed command or persona its entry in `.opencode/opencode.jsonc` in the same commit.
- After you edit a command or a persona, ask the user to run `/reload` before you test it: OpenCode keeps the text it
  read when the configuration loaded.
- Before you report the work as done, run `python3 tools/tests/run.py`, `python3 tools/bla-check links .` and
  `npx -y markdownlint-cli2@0.18.1 "**/*.md"`. When one cannot run here, say which one.

## When you release a version

Only when the user asks for one, and only when an adopter would notice the change (`CHANGELOG.md` → *The limitation,
stated as a rule*).

1. Put the same version in `VERSION`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` and a new
   `## x.y.z — <date>` heading in `CHANGELOG.md`, in the commit that makes the change. CI does not compare
   `marketplace.json`.
2. Run every check above, then push `main` and wait for the `check` workflow to pass.
3. Tag that commit `vx.y.z`, push the tag, and create the GitHub release titled `vx.y.z — <What Changed>`. Follow the
   notes of the previous one: `gh release view`.
