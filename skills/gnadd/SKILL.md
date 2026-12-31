---
name: gnadd
description: >-
  GNADD, the workflow where GitHub issues, branches, and PRs are the only
  project record. Use in a repo that runs GNADD (its CLAUDE.md or AGENTS.md
  has a GNADD section), or when the user names GNADD, for: getting oriented,
  what is open, what to do next (prime); filing an issue or backlog item
  (new-issue); starting or resuming an issue (start); committing or saving
  progress (checkpoint); finishing an issue, opening its PR, merging, cleanup
  (ship); landing a trivial fix with no issue (quickfix); setting up a repo
  (init); writing or revising VISION.md (vision); checking a repo follows the
  workflow (audit); and questions about GNADD, updating it, or repairing a bad
  git state (help).
argument-hint: "[prime | new-issue | start N | checkpoint | ship | quickfix | init | vision | audit | help]"
---

# GNADD

Git-Native Agent-Driven Development: a deliberate workflow with the user in
the loop. GitHub is the system of record. Issues hold intent, branches hold
work, PRs record what shipped, and git history is the audit trail. No task
files, no progress notes.

## First: open the step

Everything this skill does is in a step file. Match the request to one step,
then **read that file in full before doing anything else**, and follow it.
This page says how the steps fit together. It does not say how to do any of
them, so never carry out a step from this page or from memory.

| The user wants to | Step | Read |
|---|---|---|
| Get oriented, see what is open, decide what is next | `prime` | [steps/prime.md](steps/prime.md) |
| Capture new work as an issue | `new-issue` | [steps/new-issue.md](steps/new-issue.md) |
| Begin or resume an issue | `start` | [steps/start.md](steps/start.md) |
| Commit or save progress | `checkpoint` | [steps/checkpoint.md](steps/checkpoint.md) |
| Finish an issue: verify, open the PR, merge, clean up | `ship` | [steps/ship.md](steps/ship.md) |
| Land one trivial change with no issue | `quickfix` | [steps/quickfix.md](steps/quickfix.md) |
| Set up a repo | `init` | [steps/init.md](steps/init.md) |
| Write or revise `VISION.md` | `vision` | [steps/vision.md](steps/vision.md) |
| Check how well a repo follows the workflow | `audit` | [steps/audit.md](steps/audit.md) |
| Understand GNADD, update it, or repair a bad git state | `help` | [steps/help.md](steps/help.md) |

- `/gnadd <step> [details]` names the step. The words after it are the step's
  input.
- With no step named, pick the one that fits the request. If two fit, ask
  which. With no request at all, show this table's first two columns and ask.
- When the work moves to another step, read that step's file then too.
- After a long session is compacted, a step file may be gone from your
  context while this page is still here. If you cannot see the step's text,
  read the file again before going on.

`<skill-dir>` in a step file is the folder that holds this page. The script
is `<skill-dir>/gnadd.sh`.

## How the steps fit

`init` and `vision` happen once per project. Then the loop: `prime` to see
where things stand, `new-issue` to agree what to build, `start` to branch and
agree a plan, rounds of build, `checkpoint`, and feedback, then `ship`.
`quickfix` is the short path for a trivial change. `/yolo-gnadd` is a separate
skill that runs the loop unattended. Only the user can start it, by typing it.

## True in every step

- The user decides at every stop. A step's stops are not optional, and silence
  is not a yes.
- Git mechanics run through the script, never improvised commands. When it
  exits with `state=<NAME>`, that is a decision for the user: say what it
  means and ask. Never work around it.
- Never reset `main`, force-push, or resolve a conflict on your own.
- Files describe, they do not track. Anything that must be kept up to date
  belongs in an issue, a PR, or a commit.
