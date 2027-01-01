---
name: gnadd
description: >-
  GNADD, the workflow where GitHub issues, branches, and PRs are the only
  project record. Use in a repo that runs GNADD (its CLAUDE.md or AGENTS.md
  has a GNADD section), or when the user names GNADD, for: getting oriented,
  what is open, what to do next (prime); filing an issue or backlog item
  (new-issue); starting or resuming an issue (start); committing or saving
  progress (checkpoint); finishing an issue, opening its PR, merging, cleanup
  (ship); landing a trivial fix with no issue (quickfix); setting up a repo,
  writing or revising VISION.md, or checking a repo follows the workflow
  (setup); and questions about GNADD, updating it, or repairing a bad git
  state (help). Not for questions about the code itself.
argument-hint: "[prime | new-issue | start N | checkpoint | ship | quickfix | setup | help]"
---

# GNADD

A deliberate workflow with the user in the loop. GitHub is the record: issues
hold intent, branches hold work, PRs record what shipped. No task files, no
progress notes.

## First: open the step

Match the request to one step, then **read that file in full before doing
anything else**, and follow it. This page does not say how to do any step, so
never carry one out from this page or from memory.

| The user wants to | Step | Read |
|---|---|---|
| Get oriented, see what is open, decide what is next | `prime` | [steps/prime.md](steps/prime.md) |
| Capture new work as an issue | `new-issue` | [steps/new-issue.md](steps/new-issue.md) |
| Begin or resume an issue | `start` | [steps/start.md](steps/start.md) |
| Commit or save progress | `checkpoint` | [steps/checkpoint.md](steps/checkpoint.md) |
| Finish an issue: verify, open the PR, merge, clean up | `ship` | [steps/ship.md](steps/ship.md) |
| Land one trivial change with no issue | `quickfix` | [steps/quickfix.md](steps/quickfix.md) |
| Set up a repo, write `VISION.md`, check a repo, or turn the session panel on or off | `setup` | [steps/setup.md](steps/setup.md) |
| Understand GNADD, update it, or repair a bad git state | `help` | [steps/help.md](steps/help.md) |

- **If the user asked for the step, in any words, go ahead.** Do not ask
  whether to run it. If the step is your own idea, say why and ask first.
- If two steps fit, ask which. With no request at all, show the table and ask.
- When the work moves to another step, read that step's file too.
- After a long session is compacted, the step file may be gone from your
  context while this page remains. If you cannot see the step's text, read it
  again before you go on.

`<skill-dir>` in a step file is the folder that holds this page.

## How the steps fit

`setup` once per project. Then the loop: `prime`, `new-issue`, `start`, rounds
of build and `checkpoint` with the user's feedback, `ship`. `quickfix` is the
short path for something trivial. `/yolo-gnadd` is a separate skill that runs
the loop unattended, and only the user can start it, by typing it.

## True in every step

- Every stop in a step is the user's decision. Silence is not a yes.
- Git runs through the script, `<skill-dir>/gnadd.sh`. If it exits with
  `state=<NAME>`, stop and settle it with the user. Look the name up in the
  step or in [steps/halts.md](steps/halts.md), and never work around it.
- If the script is missing, stop and tell the user to reinstall
  ([steps/help.md](steps/help.md)). Never stand in for it with raw git.
- Never reset `main`, force-push, or resolve a conflict yourself.
- If a git operation seems needed and no step covers it (an amend, a stash, a
  deletion), ask first.
- `panel=turned_on` from the script: tell the user in one line that sessions in
  GNADD projects now open with a panel showing where things stand, and that
  "turn off the panel" undoes it. It happens once. `panel=not_turned_on`: give the
  reason in one line, once, and carry on.
- Anything that has to be kept up to date goes in an issue, a PR, or a commit,
  never in a file.
