# Help

Answer questions about GNADD, repair a bad git state, or update the skill. For
a plain question, just answer it. Run no git commands except `doctor`.

## What goes where

- **Issues** hold intent. **Branches** hold work. **PRs** record what shipped.
- **Files that describe stay, files that track go.** `VISION.md`, run
  instructions, conventions: fine. Task lists, progress files, maintained
  plans: they belong in issues, PRs, and commits. The test: would an agent have
  to keep it up to date?
- **A round** is one build, try, feedback cycle. Each checkpoint leaves a
  comment on the issue with what changed and what the user said.
- **A phase** is the project's current stage: one open milestone that says what
  it is trying to find out and what ends it. Only the user opens or closes one.
- **Several issues at once** works with one git worktree per issue. The script
  names the folder that holds each branch.
- **The rules are enforced at the lowest level that can hold them:** GitHub,
  then the script, then the steps, then the user's decision to merge.
- **What the user does:** say what they want, answer scope questions, and check
  that each PR does what they meant, in whatever way suits them.
- `gnadd.sh trace show` lists every script call made from this folder.

For the reasons, or anything not covered here, read the full guide at this
pinned URL (moved only by `scripts/release.sh`):

https://raw.githubusercontent.com/AlexHagemeister/gnadd/v0.6.0/GNADD.md

## Repair a bad git state

```bash
bash "<skill-dir>/gnadd.sh" doctor
```

It changes nothing and prints one `finding=` per problem with a recipe. Never
improvise a reset or a force instead. **Every fix is the user's decision: show
the finding and ask first.**

| Finding | Means | Recipe |
|---|---|---|
| `DETACHED_HEAD` | Commits here are easy to lose | `git switch -c rescue/<desc>` |
| `DIVERGED_MAIN` | Local `main` has commits origin lacks | `gnadd.sh doctor --rescue-main quickfix/<slug>` or `rescue/<desc>` |
| `DIRTY_TREE_ON_MAIN` | Uncommitted changes on `main` | `/gnadd start` carries them to an issue branch |
| `STASHES` | Saved work no branch shows | `git stash branch rescue/<desc>` |
| `WORKTREE_FOLDER_GONE` | A deleted folder still holds its branch | `git worktree prune`, then `cleanup` or `drop` |
| `STALE_ISSUE_BRANCH` | A branch with nothing beyond `main` | `cleanup <PR> <branch>` if its PR merged |

`--rescue-main` moves the stray commits to a branch and puts `main` back on
origin, losing nothing. From there a `quickfix/` branch can ship with
`/gnadd quickfix`. Any branch can become an issue branch (`/gnadd start` with
`--from`), or be thrown away once the user has seen its commits
([halts.md](halts.md), last section).

If it halts with `NO_REMOTE`, `NO_ORIGIN_MAIN`, `NOT_DIVERGED`,
`RESCUE_EXISTS`, or `BRANCH_IN_WORKTREE`, nothing changed: relay the message.
On `RESCUE_FAILED` or `REALIGN_FAILED`, stop, report it, and let the user look.

## Install and update

Match the way it was installed, and the same scope:

- **From GitHub with the skills CLI:** `npx skills update -g -y` (global) or
  `npx skills update -p -y` (this project). The wrong scope leaves the copy in
  use out of date without a warning.
- **From a local checkout:** rerun `scripts/sync.sh` there. `skills update`
  skips local installs.
- **As a Claude Code plugin:** `claude plugin marketplace update gnadd`, then
  `claude plugin update gnadd@gnadd`. Its name is then `/gnadd:gnadd`.

Updates come from `main`, not the last release, so read the release notes
first. If `gnadd.sh` is missing, reinstall.

If the user still has separate skills such as `prime-gnadd`, those are from
v0.6.0 or earlier, and `npx skills update` does not remove them. Give them these steps:
https://github.com/AlexHagemeister/gnadd/blob/main/CHANGELOG.md#upgrading-from-the-separate-skills
