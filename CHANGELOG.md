# Changelog

This library is distributed by copying: an adopter copies `skills/`, or one harness command directory, into
their own project. Until now the only version anywhere was the `version` field in
`.claude-plugin/plugin.json`, which a copy-based adopter never sees, so nobody could tell what they had
copied. The marker is now `VERSION` at the repository root — one line, a bare `x.y.z` string, readable with
`cat`. `.claude-plugin/plugin.json` carries the same string, and the `version-agreement` step of
`.github/workflows/check.yml` fails the build if the two ever disagree or if the newest heading below stops
naming the current version.

## The limitation, stated as a rule

**A normal pull request does not write this changelog. Only a change that affects users does.**

A changelog that records every commit is a second, worse `git log`: it grows faster than anyone reads it, and
the one entry a reader needed is buried under typo fixes. So a pull request that corrects a sentence, renames
an internal heading, adds a predicate that changes no behaviour, or edits planning state writes **nothing**
here. An entry is owed only when the change alters what an adopter of this library does, reads or runs — a new
or removed command, a changed gate, a renamed artifact path, a new deterministic check they will now see fail,
a new CLI subcommand.

This is the one deliberate exception to *Keep the Documentation Truthful in the Same Commit* in `AGENTS.md`:
that section requires every cross-reference to move in the same commit as the thing it names, and this file is
exempt from the "every commit" half of it. When an entry **is** owed, it is still written in the same commit as
the change — the exemption is about which changes owe an entry, never about deferring one that does.

Dates come from `date +%Y-%m-%d` at the moment the entry is written. A guessed or backdated date is a lie with
a plausible shape, which is worse than no date.

<!-- Version headings are deliberately `## <x.y.z> — <date>`, WITHOUT square brackets. In CommonMark
     `## [0.2.0]` is a shortcut reference link, so it trips MD052 (undefined reference label) — and adding a
     definition block to silence MD052 then has to be maintained forever or it trips MD053 (unused
     definition). Both rules are enabled in .markdownlint-cli2.jsonc. Do not "fix" these headings back into
     brackets: the brackets buy nothing here, because no heading links anywhere. -->

## 0.7.1 — 2026-12-29

Two fixes in `tools/bla-check`; copy it again if you keep a copy in your project.

- **A finished spec passes.** `bla-check tasks` reported the open boxes of the template's *Completion Checklist*
  ("deployed and validated in production", "feature flag removed") as open tasks, so a spec that followed the
  template failed its final check with every task done. The list is ticked after `/build`, and it is no longer
  checked. A task named inside it still is.
- **Task ids may end in a letter.** `Task 1.1b`, the usual name for a task split during a build, was read as
  `1.1`: it was reported as missing from the document, and its state was mixed with the state of `1.1`. A spec with
  such ids can now show a `FALHA` that was hidden before, for example a `1.1b` done while a task it depends on is
  blocked.

## 0.7.0 — 2026-12-29

Changes to how `/spec`, `/build` and `/review` run, taken from one long build that used this library. Specs
already written keep working: nothing in `.bla/` has to change.

**Copy `tools/bla-check` again.** `/build` now calls `snapshot` and `tasks --since`, which an older copy does
not have.

- **Reviews stop after two rounds.** The coherence review of a spec and the post-implementation review of
  `/build` are one review and one re-review of the fixes. A blocking finding still open after that goes to
  you: `/build` reports `FAILED` and stops, where it used to have no limit. An approved review is closed.
- **A task asks before it writes a file it did not declare.** The orchestrator grants the path and records it
  in `Writes` and in the graph, makes the task wait for the other task that owns the path, or refuses. The fix
  tasks a review creates now carry an ID, `Writes`, a wave and a graph entry too, so the same checks cover them.
- **`bla-check` finds the files nobody declared.** `bla-check snapshot` prints an id before a wave is
  dispatched, and `bla-check tasks <spec> --wave <n> --since <id>` reports every path changed since then that
  no task in the wave declares, as `FALHA [wave-path-unclaimed]`. The `git diff --name-only` it replaces never
  listed new files, and blamed a wave for what earlier waves left uncommitted.
- **Findings outside a task are not lost.** Each sub-agent report ends with what it noticed and did not touch.
  `/build` keeps those findings in a `Carried Findings` table in `tasks.md`, and each one becomes a task, a
  "not doing" with its reason, or a decision for you: listed in the end-of-build summary, or, when it is
  blocking, the build stops and asks.
- **An existing test may not be weakened to pass.** `skills/test-driven-development/SKILL.md` →
  *Changing an Existing Test* says when an assertion or a snapshot may change, and asks that a guard on
  security or data be broken once to see its test fail. `/build` and `/review` treat a weakened test as
  blocking. The advice to delete a flaky test is gone: make it deterministic, or quarantine it with an owner
  and an expiry date.
- **Generated files in conflict are regenerated, not merged by hand**, and regenerating a lockfile must not
  upgrade a version neither task asked for.

## 0.6.0 — 2026-10-05

Claude Code installs the plugin from a marketplace. The repository is now its own marketplace
(`.claude-plugin/marketplace.json`), so `/plugin marketplace add robisson/build-like-amazon-agent-skills`
followed by `/plugin install build-like-amazon@build-like-amazon` replaces the clone and `--plugin-dir`.

An installed plugin used to lose the rules: Claude Code never loads a plugin's `CLAUDE.md`, so approval
gates, task markers, proportionality and API First were absent, and the `skills/`, `agents/` and `patterns/`
paths the commands cite pointed at the adopter's working directory. A `SessionStart` hook
(`hooks/hooks.json`) now prints the Critical Rules from `CLAUDE.md` and the plugin root, and each command's
path-resolution note points at that root.

The repository URLs in `.claude-plugin/plugin.json`, the README and `docs/getting-started.md` named
`robisson/build-like-amazon`, which does not exist; they name `robisson/build-like-amazon-agent-skills`, and
the clone directories in the install blocks follow.

## 0.5.0 — 2026-09-30

The 28 skills are now valid Kiro skills. Each `name` is its folder name in kebab-case, which is what Kiro
and the Agent Skills specification require — 22 carried a Title Case `name` and produced no slash command.
The human-readable title moved to the body as an H1; nothing was lost.

Kiro install changed — follow the README block. The Kiro harness now lives in `harness/kiro/` and becomes
`.kiro/` only in your project, as in aidlc-workflows; this library no longer carries a `.kiro/` of its own.
The install copies `skills/` into `.kiro/skills/` one level deep, then `harness/kiro/` into `.kiro/`: 28
slash commands named after their folders, plus `/bla`, and `.kiro/steering/bla.md`. Stop copying
`.kiro/commands/` into `.kiro/prompts/`:
that directory holds `@name` prompts, not slash commands. Two frontmatter-less files,
`.kiro/skills/amazon-build-and-deploy.md` and `.kiro/skills/amazon-working-backwards.md`, are gone — loose
`.md` files cannot be skills.

**`/bla <phase>` runs the full phase.** The 14 phase procedures ship as the `bla` skill's `references/`, so
`/bla build` follows the same procedure as `/build` in Claude Code. The personas and patterns the phases
read are installed under `.kiro/skills/bla/references/agents/` and `.kiro/skills/bla/references/patterns/`,
and `.kiro/steering/bla.md` maps every library path the skills cite to where it was installed.

**No custom agent and no `cli.json`.** The flow runs on Kiro's default agent, which loads skills, steering
and `AGENTS.md` on its own. A custom agent loads none of them unless it declares them, so one would add
nothing and would replace your default agent and its MCP servers.

To upgrade a Kiro project from 0.4.0: delete `.kiro/skills/amazon/`, the two `.kiro/skills/amazon-*.md`
routers and the 14 phase files the old install copied under `.kiro/prompts/`, then re-run the README block.
Nothing in `.bla/` changes.

New CI checks: `skill-spec` fails with `FALHA [skill-name-invalid]` when a skill's `name` is not its folder
name and `FALHA [skill-description-invalid]` when `description` is missing or over 1024 characters, in
`skills/` and `harness/kiro/skills/`; `kiro-install` runs the README's Kiro block in a temporary directory
and fails with `FALHA [kiro-install]` when an installed file is missing or differs from the library, or a
path an installed file cites does not resolve.

## 0.4.0 — 2026-09-23

Flow artifacts moved out of `docs/` and into `.bla/`. `docs/` in an adopter's project no longer means two
things at once — this library's documentation and the adopter's own PR/FAQs, design docs and runbooks.

What changed for a user of the library:

- **Every artifact path is now under `.bla/`.** `.bla/working-backwards/`, `.bla/design/`, `.bla/specs/`,
  `.bla/reviews/`, `.bla/deployment/`, `.bla/operations/`, `.bla/coe/`,
  `.bla/implementation-memory.md`, `.bla/metrics.jsonl`. The spec trio moved too: a spec is
  `.bla/specs/<slice-name>/`, not a root-level directory.
- **The metric series lost its prefix:** `docs/bla-metrics.jsonl` is now `.bla/metrics.jsonl`. Pass the new
  path to `python3 tools/bla-check metrics`.
- **A new deterministic check, `artifact-location`,** fails the build if a flow artifact is declared outside
  `.bla/`. It excludes this file, which is why the table below may still name old paths.
- No command, skill, agent, gate, severity label or verdict label was renamed.

### Migration — one `git mv` per line

Flow artifacts now live in `.bla/`. `docs/` keeps only this library's own documentation. If you have
artifacts from 0.3.0 or earlier, move them:

| Old | New |
|---|---|
| `docs/working-backwards/` | `.bla/working-backwards/` |
| `docs/design/` | `.bla/design/` |
| `docs/reviews/` | `.bla/reviews/` |
| `docs/deployment/` | `.bla/deployment/` |
| `docs/operations/` | `.bla/operations/` |
| `docs/coe/` | `.bla/coe/` |
| `specs/` | `.bla/specs/` |
| `docs/implementation-memory.md` | `.bla/implementation-memory.md` |
| `docs/bla-metrics.jsonl` | `.bla/metrics.jsonl` |

One `git mv` per line resolves it — `mkdir -p .bla && git mv docs/design .bla/design`, and so on. Nothing
inside the files changes: no artifact was renamed except the metric series, which loses the `bla-` prefix
because it stutters inside a folder already called `.bla`. `.bla/` is a hidden dotfolder — list it with
`ls -la` — and it is meant to be **committed**, not ignored: a reviewer cannot approve a PR/FAQ, a design
doc or a threat model that is not in the tree.

## 0.3.0 — 2026-09-23

A minor bump: user-visible behaviour changed across three waves of work and nothing was removed. No command,
phase, gate, severity label or verdict label was renamed, so an adopter on 0.1.0 can copy 0.3.0 over their
tree without re-learning anything.

What changed for a user of the library:

- **A blocking finding now blocks.** `BLOCKING` (and every alias on disk) removes the option to approve and
  advance a gate; accepting one is a row in the accepted-risk table with a mitigation, an owner and a date,
  not a sentence in chat. The canonical severity scale (BLOCKING / IMPORTANT / MINOR / QUESTION) and verdict
  scale (APPROVED / APPROVED WITH NOTES / NOT APPROVED / INCOMPLETE) are declared once in `AGENTS.md` and map
  the aliases that already existed. Nothing was renamed.
- **Review output is addressable.** Every reviewer persona ends its report with a parseable verdict block, and
  every finding carries an anchor, an ID, Impact, Confidence, a minimal fix and a Status — so a finding can be
  cited, tracked and closed instead of re-read. A report with no parseable verdict counts as BLOCKING.
- **Deterministic checks, and CI that runs them.** `tools/bla-check` ships as a standard-library Python 3 CLI
  (`links`, `tasks`, `metrics`) with its own self-test, and `.github/workflows/check.yml` re-runs on every
  pull request what used to be convention in prose: README counts against disk, skill and agent frontmatter
  shape, severity and verdict label integrity, every repository path cited in prose, relative links,
  markdownlint at a pinned version, and a secret scan. Every failure prints one `FALHA [rule-name]` line.
- **`docs/artifact-catalog.md`.** One index of every artifact the workflow produces: who writes it, where it
  lands, which template shapes it and who consumes it. Three templates were orphans before it existed; the
  catalog is checked against disk in both directions.
- **Proportionality is readable, not inferred.** The ceremony ladder in `skills/using-amazon-skills/SKILL.md`
  carries a column per knob — mandatory bar raisers, deterministic verification that runs, completion
  evidence required, iteration budget, and flow events emitted — so what a level costs is in its row. No
  level was added.
- **Implementation memory is wired to the phases that can use it.** Rule selection now runs at `/design`
  (Step 0e) and `/spec` as well as `/build`, and the `Phase` field a rule carries is what selects it, so a
  rule accepted for a phase with a capture hook can actually be selected. The 12-rule cap is unchanged and
  enforced by CI.
- **Flow metrics, six events and nothing more.** `docs/flow-metrics.md` defines an opt-in, append-only JSONL
  series (`phase_started`, `phase_completed`, `spec_completed`, `gate_approved`, `gate_rework`,
  `review_blocking_finding`) emitted only at Medium ceremony and above, with a single declared owner per
  event; `bla-check metrics` validates a series and aggregates cycle time and rework. Measurement never
  blocks: a missing file is one `AVISO` line and the work continues. This repository deliberately ships no
  series of its own — a committed one would be fabricated data.
- **The harness command directories have a parity contract.** `.gemini/commands/` and `.kiro/commands/` are
  hand-synced mirrors of the canonical `.claude/commands/`, and that is now asserted by a CI predicate
  instead of being hoped for. No generator was introduced, and no command body was replaced by a pointer: a
  pointer resolves at none of the bases the copy-based install paths produce.
- **The version marker itself**, described at the top of this file, plus this changelog and the rule that
  governs it.

Explicitly not in this release, and not planned by it: an installer, a binary, a preview channel, an install
manifest, per-file hashes, or any manifest or lockfile. There is still no `package.json`, no
`pyproject.toml`, no `requirements.txt` and no lockfile anywhere in this repository, and a CI predicate keeps
it that way.

## 0.2.0 — 2026-05-29

Tagged as `v0.2.0` at the time and never written up, so this entry is reconstructed from history rather than
from a record kept at the moment — the date is the commit date of the tagged merge, not a chosen one. Added
the implementation quality memory flow with semi-automatic triggers, multi-source capture and structured
matching; made agent persona loading explicit at each call site; added the Agentic AI and SaaS Architecture
patterns plus `patterns/INDEX.md` for lightweight pattern selection; added the mandatory PR/FAQ self-check to
`skills/wb-refine/`; and added path-resolution guidance to every command file.

Read this entry as a boundary marker: the changelog and the `VERSION` marker described at the top of this
file did not exist yet at `v0.2.0`, which is why the release carries no description of its own.

## 0.1.0 — 2026-05-18

Initial release: the 28 skills, the 10 bar-raiser personas, the 4 architectural patterns, the 14 slash
commands across the supported harnesses, and `AGENTS.md` as the operating contract. The date is the day the
`version` field first appeared in `.claude-plugin/plugin.json` (commit `4e82db5`), read from history rather
than chosen — the release was never tagged, so this is the most precise date that exists.
