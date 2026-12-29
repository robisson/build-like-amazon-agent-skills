#!/usr/bin/env python3
"""Self-test for tools/bla-check.

Standard library only and no test framework: this repository must not gain a
manifest. The CLI is invoked as a subprocess with sys.executable, never imported —
the contract under test is the exit code and the printed lines, and only a
subprocess exercises that.

Run from anywhere: python3 tools/tests/run.py
"""

import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FIXTURES = os.path.join(HERE, "fixtures")
CLI = os.path.join(os.path.dirname(HERE), "bla-check")
TEMPLATE = os.path.join(
    os.path.dirname(os.path.dirname(HERE)), "skills", "spec-driven-implementation",
    "templates", "tasks-template.md")

# name, argv after the CLI, expected exit code, substrings that must appear,
# substrings that must NOT appear, reason to skip (None when active)
CASES = [
    ("tasks-clean",
     ["tasks", os.path.join(FIXTURES, "tasks-clean")], 0, [], ["FALHA"], None),
    ("tasks-open-marker",
     ["tasks", os.path.join(FIXTURES, "tasks-open-marker")], 1,
     ["FALHA [task-marker-open]"], [], None),
    ("tasks-blocked-no-reason",
     ["tasks", os.path.join(FIXTURES, "tasks-blocked-no-reason")], 1,
     ["FALHA [task-blocked-no-reason]"], [], None),
    ("tasks-dep-blocked",
     ["tasks", os.path.join(FIXTURES, "tasks-dep-blocked")], 1,
     ["FALHA [task-dep-blocked]"], ["FALHA [task-blocked-no-reason]"], None),
    ("tasks-fenced-legend",
     ["tasks", os.path.join(FIXTURES, "tasks-fenced-legend")], 0, [], ["FALHA"], None),
    ("links-broken",
     ["links", os.path.join(FIXTURES, "links-broken")], 1,
     ["FALHA [link-broken]", "nope.md"], ["a.md (resolved", "also-nope.md"], None),
    ("writes-collision",
     ["tasks", os.path.join(FIXTURES, "writes-collision")], 1,
     ["FALHA [wave-writes-intersection]", "src/api/handler.ts"], [], None),
    ("tasks-evidence-missing",
     ["tasks", os.path.join(FIXTURES, "tasks-evidence-missing")], 1,
     ["FALHA [task-evidence-missing]", "1.2.md does not exist",
      "does not open with"], ["FALHA [tasks-file-absent]", "task 1.1"], None),
    # The AVISO half of the output contract: a warning is reported and the exit code
    # stays 0. Without these three cases the invariant stated at the top of
    # tools/bla-check was asserted nowhere.
    ("tasks-no-graph",
     ["tasks", os.path.join(FIXTURES, "tasks-no-graph")], 0,
     ["AVISO [task-graph-absent]"], ["FALHA"], None),
    ("tasks-partial-graph",
     ["tasks", os.path.join(FIXTURES, "tasks-partial-graph")], 0,
     ["AVISO [task-state-unknown]", "AVISO [wave-writes-undeclared]"], ["FALHA"], None),
    # --wave is the wave-close invocation: an open marker on a task in another wave is
    # out of scope, which is the whole reason the flag exists.
    ("wave-scope-excludes-other-waves",
     ["tasks", os.path.join(FIXTURES, "tasks-open-marker"), "--wave", "2"], 0,
     [], ["FALHA"], None),
    ("wave-scope-keeps-own-wave",
     ["tasks", os.path.join(FIXTURES, "tasks-open-marker"), "--wave", "1"], 1,
     ["FALHA [task-marker-open]"], [], None),
    ("wave-scope-empty",
     ["tasks", os.path.join(FIXTURES, "tasks-open-marker"), "--wave", "9"], 0,
     ["AVISO [wave-scope-empty]"], ["FALHA"], None),
    ("wave-dep-intra",
     ["tasks", os.path.join(FIXTURES, "wave-dep-intra")], 1,
     ["FALHA [wave-dep-intra]", "task 1.2 depends on task 1.1"],
     ["FALHA [wave-writes-intersection]"], None),
    ("tasks-letter-suffix",
     ["tasks", os.path.join(FIXTURES, "tasks-letter-suffix")], 1,
     ["FALHA [task-dep-blocked]", "task 2.1 is done while its dependency task 1.1b"],
     ["FALHA [task-graph-orphan]"], None),
    ("tasks-completion-checklist",
     ["tasks", os.path.join(FIXTURES, "tasks-completion-checklist")], 1,
     ["Fix without a task id", "Appended inside the checklist", "Step of an appended task"],
     ["deployed and validated", "Feature flag removed"], None),
    # `metrics` — the six flow-metric events of docs/flow-metrics.md. One case per rule,
    # plus the two cases that pin the opt-in contract: an absent file and an incomplete
    # pair are both AVISO and exit 0, because measurement must never block a phase.
    ("metrics-clean",
     ["metrics", os.path.join(FIXTURES, "metrics-clean", "metrics.jsonl")], 0,
     ["cycle time per (phase, spec)", "rework per phase",
      "design", "spec=checkout-api", "level=medium", "source=/build"],
     ["FALHA", "AVISO", "n/a"], None),
    ("metrics-file-absent",
     ["metrics", os.path.join(FIXTURES, "metrics-clean", "does-not-exist.jsonl")], 0,
     ["AVISO [metrics-file-absent]"], ["FALHA"], None),
    ("metrics-unpaired",
     ["metrics", os.path.join(FIXTURES, "metrics-unpaired", "metrics.jsonl")], 0,
     ["AVISO [metrics-unpaired]", "no phase_completed", "n/a"], ["FALHA"], None),
    ("metrics-out-of-order",
     ["metrics", os.path.join(FIXTURES, "metrics-out-of-order", "metrics.jsonl")], 1,
     ["FALHA [metrics-out-of-order]", "aggregation skipped"],
     ["cycle time per", "FALHA [metrics-malformed]"], None),
    ("metrics-unknown-event",
     ["metrics", os.path.join(FIXTURES, "metrics-unknown-event", "metrics.jsonl")], 1,
     ["FALHA [metrics-unknown-event]", "documents_produced"],
     ["FALHA [metrics-malformed]"], None),
    ("metrics-duplicate-start",
     ["metrics", os.path.join(FIXTURES, "metrics-duplicate-start", "metrics.jsonl")], 1,
     ["FALHA [metrics-duplicate-phase-start]", "the first, at line 1, is the one preserved"],
     ["FALHA [metrics-out-of-order]"], None),
    ("metrics-malformed",
     ["metrics", os.path.join(FIXTURES, "metrics-malformed", "metrics.jsonl")], 1,
     ["FALHA [metrics-malformed]", "missing or empty required field(s): phase",
      "not a JSON object but a list", "not valid JSON"],
     ["FALHA [metrics-unknown-event]"], None),
]


def run(argv):
    process = subprocess.Popen(
        [sys.executable, CLI] + argv,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    output = process.communicate()[0].decode("utf-8", "replace")
    return process.returncode, output


SPEC = ".bla/specs/slice"
WAVE_TASKS = """# Tasks

- [x] **Task 1.1** First
- [x] **Task 2.1** Second
- [x] **Task 2.2** Third

```json
{"tasks": {
  "1.1": {"depends_on": [], "wave": 1%s},
  "2.1": {"depends_on": ["1.1"], "wave": 2%s},
  "2.2": {"depends_on": ["1.1"], "wave": 2}
}}
```
"""


def wave_path_cases():
    """Yield (name, problems) for `snapshot` and `tasks --since`.

    These need a git working tree with real changes in it, which a fixture directory
    cannot hold, so each case builds one in a temporary directory.
    """
    def git(root, *args):
        subprocess.run(
            ["git", "-C", root, "-c", "user.name=t", "-c", "user.email=t@example.com",
             "-c", "commit.gpgsign=false"] + list(args),
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def write(root, path, text):
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(text)

    def project(root, declared=True):
        """A committed project, then an uncommitted wave 1, as `/build` leaves it."""
        writes = (', "writes": ["src/one.py"]', ', "writes": ["src/two.py", "gen/"]')
        write(root, SPEC + "/tasks.md", WAVE_TASKS % (writes if declared else ("", "")))
        write(root, "src/one.py", "1\n")
        write(root, "src/old.py", "old\n")
        write(root, "notes.txt", "untracked before the wave\n")
        git(root, "init", "-q")
        git(root, "add", "src", ".bla")
        git(root, "commit", "-q", "-m", "base")
        write(root, "src/one.py", "1 changed by wave 1\n")

    def verdict(result, code, present=(), absent=()):
        problems = []
        if result[0] != code:
            problems.append("expected exit %d got %d" % (code, result[0]))
        problems += ["missing %r" % text for text in present if text not in result[1]]
        problems += ["unexpected %r" % text for text in absent if text in result[1]]
        if problems:
            problems.append("output: %r" % result[1])
        return problems

    with tempfile.TemporaryDirectory() as root:
        project(root)
        spec = os.path.join(root, SPEC)
        code, output = run(["snapshot", root])
        before = output.strip()
        yield "snapshot-prints-an-id", verdict((code, output), 0) or (
            [] if re.match(r"^[0-9a-f]{40,64}$", before) else ["not an id: %r" % output])
        staged = subprocess.check_output(["git", "-C", root, "diff", "--cached", "--name-only"])
        yield "snapshot-leaves-the-index-alone", ["staged: %r" % staged] if staged else []

        # Work of an earlier wave and files nobody tracks predate the snapshot, so
        # neither is blamed on this wave. Its own claims and bookkeeping pass too.
        write(root, "src/two.py", "2\n")
        write(root, "gen/deep/file.py", "generated\n")
        write(root, SPEC + "/.reports/2.1.md", "**Agent:** 2.1\n")
        write(root, SPEC + "/.reports/2.2.md", "**Agent:** 2.2\n")
        write(root, SPEC + "/tasks.md",
              open(os.path.join(spec, "tasks.md"), encoding="utf-8").read() + "\nNote.\n")
        since = ["tasks", spec, "--wave", "2", "--since"]
        yield "since-clean-wave", verdict(
            run(since + [before]), 0, [], ["FALHA", "wave-paths-unchecked"])

        # A new file git does not track, a deletion, and a file only wave 1 declares.
        write(root, "src/surprise.py", "undeclared\n")
        os.remove(os.path.join(root, "src/old.py"))
        write(root, "src/one.py", "changed again by wave 2\n")
        yield "since-unclaimed-paths", verdict(
            run(since + [before]), 1,
            ["FALHA [wave-path-unclaimed]", "src/surprise.py", "src/old.py", "src/one.py"],
            ["src/two.py", "gen/deep", "notes.txt", ".reports"])

        # A commit is a valid starting point as well.
        yield "since-accepts-a-commit", verdict(
            run(since + ["HEAD"]), 1, ["src/surprise.py"], ["src/two.py"])
        yield "since-empty-wave", verdict(
            run(["tasks", spec, "--wave", "9", "--since", before]), 0,
            ["AVISO [wave-scope-empty]"], ["FALHA"])
        yield "since-unknown-id", verdict(
            run(since + ["no-such-id"]), 1, ["FALHA [wave-ref-unresolved]"],
            ["FALHA [wave-path-unclaimed]"])

    with tempfile.TemporaryDirectory() as root:
        # `writes` is relative to the project that holds .bla/, not to the git root.
        project(os.path.join(root, "app"))
        nested = os.path.join(root, "app", SPEC)
        code, output = run(["snapshot", os.path.join(root, "app")])
        write(root, "app/src/two.py", "2\n")
        write(root, "app/src/surprise.py", "undeclared\n")
        yield "since-project-below-git-root", verdict(
            run(["tasks", nested, "--wave", "2", "--since", output.strip()]), 1,
            [" src/surprise.py "], ["src/two.py"])

    with tempfile.TemporaryDirectory() as root:
        # Ignoring a file that was already there is not a change to that file.
        project(root)
        write(root, "dist/old.js", "built before the wave\n")
        code, output = run(["snapshot", root])
        write(root, ".gitignore", "dist/\n")
        yield "since-newly-ignored-file", verdict(
            run(["tasks", os.path.join(root, SPEC), "--wave", "2", "--since", output.strip()]),
            1, [".gitignore changed"], ["dist/old.js"])

    with tempfile.TemporaryDirectory() as root:
        project(root)
        write(root, SPEC + "/tasks.md", "# Tasks\n\n- [x] **Task 1.1** First\n")
        yield "since-without-graph", verdict(
            run(["tasks", os.path.join(root, SPEC), "--since", "HEAD"]), 0,
            ["AVISO [task-graph-absent]", "AVISO [wave-paths-unchecked]"], ["FALHA"])

    with tempfile.TemporaryDirectory() as root:
        project(root, declared=False)
        code, output = run(["snapshot", root])
        write(root, "src/surprise.py", "undeclared\n")
        yield "since-spec-without-writes", verdict(
            run(["tasks", os.path.join(root, SPEC), "--wave", "2", "--since", output.strip()]),
            0, ["AVISO [wave-paths-unchecked]"], ["FALHA"])

    with tempfile.TemporaryDirectory() as root:
        write(root, SPEC + "/tasks.md", WAVE_TASKS % ("", ', "writes": ["src/two.py"]'))
        yield "since-outside-git", verdict(
            run(["tasks", os.path.join(root, SPEC), "--wave", "2", "--since", "HEAD"]),
            0, ["AVISO [wave-paths-unchecked]"], ["FALHA"])
        yield "snapshot-outside-git", verdict(run(["snapshot", root]), 2, ["not a git"])


def finished_template_case():
    """A spec that follows the shipped template and finished every task must be green."""
    with open(TEMPLATE, encoding="utf-8") as handle:
        tasks, heading, checklist = handle.read().partition("## Completion Checklist")
    with tempfile.TemporaryDirectory() as root:
        with open(os.path.join(root, "tasks.md"), "w", encoding="utf-8") as handle:
            handle.write(tasks.replace("- [ ]", "- [x]") + heading + checklist)
        code, output = run(["tasks", root])
    problems = [] if heading and "- [ ]" in checklist else ["the template has no open checklist"]
    if code != 0 or "FALHA" in output:
        problems.append("exit %d, output: %r" % (code, output))
    return "tasks-finished-template", problems


def main():
    passed = 0
    failed = 0
    skipped = 0
    for name, argv, expected_exit, expect, reject, skip in CASES:
        if skip:
            print("SKIP %s: %s" % (name, skip))
            skipped += 1
            continue
        code, output = run(argv)
        problems = []
        if code != expected_exit:
            problems.append("expected exit %d got %d" % (expected_exit, code))
        for needle in expect:
            if needle not in output:
                problems.append("missing %r in output" % needle)
        for needle in reject:
            if needle in output:
                problems.append("unexpected %r in output" % needle)
        if problems:
            failed += 1
            print("FAIL %s: %s" % (name, "; ".join(problems)))
            for line in output.strip().split("\n"):
                if line:
                    print("     | %s" % line)
        else:
            passed += 1
            print("ok %s" % name)

    code, output = run(["--help"])
    if output.count("not implemented") == 2:
        passed += 1
        print("ok help-registers-unimplemented")
    else:
        failed += 1
        print("FAIL help-registers-unimplemented: expected 2 'not implemented' "
              "entries, got %d" % output.count("not implemented"))

    # The --json contract is documented as mandatory and stable, so it is asserted as
    # a shape and not as a substring: one array, one object per finding, exactly the
    # five declared keys, and nothing printed alongside it.
    code, output = run(["--json", "tasks", os.path.join(FIXTURES, "tasks-open-marker")])
    problems = []
    if code != 1:
        problems.append("expected exit 1 got %d" % code)
    try:
        parsed = json.loads(output)
    except ValueError as error:
        parsed = None
        problems.append("output is not one JSON document: %s" % error)
    if isinstance(parsed, list):
        if len(parsed) != 1:
            problems.append("expected 1 finding, got %d" % len(parsed))
        for item in parsed:
            keys = sorted(item)
            if keys != ["line", "message", "path", "rule", "severity"]:
                problems.append("unexpected key set %r" % keys)
            if item.get("severity") != "FALHA" or item.get("rule") != "task-marker-open":
                problems.append("unexpected finding %r" % item)
    elif parsed is not None:
        problems.append("expected a JSON array, got %s" % type(parsed).__name__)
    if problems:
        failed += 1
        print("FAIL json-contract: %s" % "; ".join(problems))
    else:
        passed += 1
        print("ok json-contract")

    for name, problems in list(wave_path_cases()) + [finished_template_case()]:
        if problems:
            failed += 1
            print("FAIL %s: %s" % (name, "; ".join(problems)))
        else:
            passed += 1
            print("ok %s" % name)

    tail = "%d passed, %d failed" % (passed, failed)
    if skipped:
        tail += ", %d skipped" % skipped
    print(tail)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
