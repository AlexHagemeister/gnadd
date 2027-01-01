# Halts

What the script's `state=` halts mean. A halt is the workflow working: no work
is lost, though you may now be on another branch, so check before going on. Tell the user what it means, and let them
decide. Never work around one with raw git, never force, never reset.

The script prints its own message and often a recipe or a folder
(`worktree=`). Relay that along with the row.

## Getting onto a branch or back to main

| State | Means | Do |
|---|---|---|
| `DIRTY_TREE` | Uncommitted changes | The user picks: commit, stash, or abort |
| `DIVERGED_MAIN` | Local `main` has commits origin lacks | Stop. Show them. Offer `doctor --rescue-main <name>`, from the folder the note names. Never pull or reset |
| `FF_REFUSED` | `main` cannot fast-forward | Stop and report. Never retry without fast-forward only |
| `BRANCH_DIVERGED_FROM_REMOTE` | The branch and its remote split | Stop and report. Do not merge or rebase |
| `BRANCH_IN_WORKTREE` | Another folder holds the branch | Work in that folder, or run the script's recipe. If the folder is gone, `git worktree prune` and rerun. If it is mid-rebase, the user finishes that first. Never remove or move a folder |
| `CHECKOUT_REFUSED` | Git refused the checkout | Stop and report git's reason |
| `NOT_ON_MAIN` | `--carry` (or `init land`) ran off `main` | Go back to where the changes are, and ask |
| `CARRY_HAS_EXISTING_BRANCH` | `--carry`, but the issue has a branch | Offer a supervised stash, or abort |
| `FROM_NOT_FOUND`, `FROM_IS_MAIN`, `FROM_HAS_EXISTING_BRANCH` | `--from` cannot use that branch | Report and ask. Never merge two branches to fix it |
| `SETUP_FAILED` | The `Worktree setup:` command failed. You are on the branch, but the folder is not ready | Stop, show the output, write no code. Once fixed, rerun plain `start <N> <slug>` |
| `SETUP_NEEDS_APPROVAL` | The `Worktree setup:` command is not the one on `main`, so nothing ran. You are on the branch | Show the user the whole `setup_command=` line and what it does. Run the printed `--approve-setup` command only on their yes. If they say no, run nothing. Work can go on without the setup, though `start` asks again in this folder. Never approve it yourself |
| `QF_BRANCH_EXISTS` | That quickfix branch exists | Finish or drop the old one, on the user's word |
| `DETACHED_HEAD`, `NOT_ISSUE_BRANCH`, `NOT_QUICKFIX_BRANCH`, `ON_MAIN` | Wrong place for this command | Stop. Agree where the work belongs |

## Pushing and posting

| State | Means | Do |
|---|---|---|
| `NOTHING_TO_SHIP`, `QF_NOTHING_TO_GUARD` | No commits beyond `origin/main` | Say so. Check the work was committed here |
| `PUSH_FAILED` | Nothing pushed, the commit is safe | Report. Rerun when the user has checked network and access. Never force |
| `COMMENT_FAILED`, `ROUND_READ_FAILED`, `QUESTION_READ_FAILED` | GitHub could not be written or read | Report what is unknown or unposted. Rerun when the user says so. Never treat it as "none" |
| `PR_CREATE_FAILED` | Pushed, but no PR | Create it with `gh pr create`, then carry on |

## Merging and cleaning up

| State | Means | Do |
|---|---|---|
| `PR_NOT_FOUND` | No PR has that number | Recheck it. It is not the issue number |
| `PR_NOT_OPEN` | Already merged or closed | Say which. Go on only if it merged |
| `PR_CONFLICTING` | Conflicts with `main` | The user resolves it |
| `MERGEABILITY_UNKNOWN`, `CHECKS_PENDING` | GitHub is not done | Wait and rerun |
| `CHECK_FAILED` | A check is red | Stop and discuss. Going on is the user's call |
| `NO_CHECKS` | Nothing automated ran | `--no-check` only on the user's word |
| `MERGE_FAILED` | gh refused | Stop and report |
| `NOT_MERGED` | The PR did not merge, so nothing was deleted | Stop and report |
| `ON_TARGET_BRANCH` | You are standing on the branch | Run `sync-main`, then rerun |
| `BRANCH_MISMATCH` | The branch is not that PR's | Find the right pair |
| `UNMERGED_COMMITS` | Commits were added after the merge and never shipped | The user decides: a new PR, or drop them. Never delete around it |
| `DELETE_REFUSED` | Git refused to delete it | Stop and report git's reason |
| `PHASE_NOT_FOUND`, `PHASE_OPEN`, `PHASE_CLOSE_FAILED`, `PHASE_CREATE_FAILED` | Wrong title, one is still open, or GitHub refused | Report it. Phases open and close only on the user's word |

## Throwing a branch away

Only when the user asks to discard a rescued branch:

```bash
bash "<skill-dir>/gnadd.sh" sync-main
bash "<skill-dir>/gnadd.sh" drop <branch>
```

`DROP_NEEDS_CONFIRM` lists the commits that would be lost. Show them, and rerun
with `--yes` only on the user's word. If origin still has the branch, leave
that to the user. `DROP_MAIN` and `DROP_NOT_FOUND`: wrong name, so ask.
