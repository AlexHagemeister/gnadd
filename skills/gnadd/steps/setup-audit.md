# Audit

Is this repo aligned with GNADD, and what is the smallest set of fixes? This is
read-only: do not create, edit, stage, commit, stash, or delete files, and file
no issues. Do not read source code or dig through commit history.

## 1. Context files

The test for every file: would an agent have to keep it up to date? If yes, it
tracks, and it does not belong. For the reasoning, read Part 1 of the guide (a
local `GNADD.md`, or this pinned URL, moved only by `scripts/release.sh`):

https://raw.githubusercontent.com/AlexHagemeister/gnadd/v0.7.0/GNADD.md

```bash
find . -maxdepth 4 -type f \( -iname 'task*.md' -o -iname 'todo*' -o -iname 'requirements.md' -o -iname 'prd.md' -o -iname 'spec.md' -o -iname 'decisions.md' -o -iname 'progress.md' -o -iname 'status.md' -o -iname 'roadmap.md' -o -iname 'session*.md' \) \
  | grep -vE '/(\.git|node_modules|vendor|dist|build|\.next|\.venv|coverage|target)/'
```

Read enough of each to judge, plus `README.md`, `VISION.md`, and the
conventions file. Content outweighs the filename.

| Found | Severity |
|---|---|
| Task lists, progress or session files, maintained plans, checkboxes, "current focus" | Violation |
| `requirements.md`, a PRD, or a spec not yet turned into `VISION.md` and issues | Warning |
| `decisions.md` or ADRs kept as live tracking | Warning |
| A README that carries vision or done-criteria | Warning |
| No `VISION.md`, or one with status, order, a plan, or library choices | Warning |
| Vision, conventions, run instructions, anything clearly archived or dated | OK |

## 2. Workflow

```bash
gh auth status
bash "<skill-dir>/gnadd.sh" state
git branch --list
gh issue list --state open
gh pr list --state open
bash "<skill-dir>/gnadd.sh" phase status
grep -l 'gnadd:conventions' CLAUDE.md AGENTS.md 2>/dev/null
```

Without `gh`, say GitHub checks were skipped and go on with the rest.

| Found | Severity |
|---|---|
| `main_state=diverged` | Violation |
| Stashes, an `issue-<N>/` branch whose issue is not open, a `rescue/` branch waiting for a decision, a branch named outside the workflow, a PR with no issue (unless a quickfix), more than one open phase | Warning |
| No GNADD block in the conventions file, no rules on `main` | Warning |
| `main` behind, an issue not started, no phase | Info |

## 3. Report

Lead with violations. For each violation and warning give the path or finding,
one line of why, and **one smallest fix**. Common ones: move open tasks to
issues and delete the file, move intent into `VISION.md`, run `/gnadd setup`,
or fix a diverged `main` with `gnadd.sh doctor`. Then list what is already
fine, briefly.

Group the fixes into slices that could each be one issue, and offer to write
the first with `/gnadd new-issue`. Never file them yourself. If something could
not be checked, say that before suggesting anything.
