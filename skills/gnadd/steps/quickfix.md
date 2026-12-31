# Quickfix

Land one trivial change on `main` through a PR, with no issue. The PR is the
record. This is a fast path through the safety rails, never around them.

Tell the user up front: they approve the PR draft, that approval also
authorizes the merge once CI passes, and any halt stops the flow. Any `state=`
not explained here: read [halts.md](halts.md) and settle it with the user.

## 1. Does it fit?

One small, self-contained change: a typo, a doc line, a config value. If it
changes behavior, needs a spec, or bundles several things, say so and go to
`/gnadd new-issue` before touching git.

## 2. Branch

```bash
bash "<skill-dir>/gnadd.sh" state
bash "<skill-dir>/gnadd.sh" quickfix start <slug>
```

- Already changed on a dirty `main`: confirm with the user, then add `--carry`.
- Already on a `quickfix/` branch: skip this. Its commits are the change.
- Dirty anywhere else: stop and settle it with the user.

## 3. Change, test, commit, push

Make the change, then:

```bash
bash "<skill-dir>/gnadd.sh" test
```

**If the tests fail, stop.** A quickfix never ships on red. `NO_TESTS`: say
nothing ran locally and go on, since CI still gates the merge. Then:

```bash
bash "<skill-dir>/gnadd.sh" guard-commit
git add <files>
git commit -m "<type>: <summary>"
bash "<skill-dir>/gnadd.sh" quickfix ship
```

- **`TOO_BIG` or `PROTECTED_PATH`:** it does not qualify. Say why, and go to
  `/gnadd new-issue`. The work is safe on the branch, and
  `start <N> <slug> --from quickfix/<slug>` moves it to the issue. The limits
  (`GNADD_QF_MAX_FILES`, `GNADD_QF_MAX_LINES`, set on the `quickfix ship`
  call) change only on the user's
  explicit word, and the PR then says so.
- **`pr_exists=true`:** resume at step 5. **`pr_exists=false` with
  `pr_state=`:** this branch had a PR already. Ask before opening another.

## 4. Open the PR

**Show the draft for approval before creating it**, and say that approving it
authorizes the merge once CI passes. The title is the commit summary. The body
says what changed and why it was worth it, then:

```markdown
Quickfix: no issue; this PR is the record. Guard-verified small diff;
merges automatically once CI passes.
```

Create it with `gh pr create --title "<title>" --body-file <path>`, and take the
PR number from the URL it prints. If a limit was raised, name it and its value there instead of "Guard-verified
small diff".

## 5. Merge when CI passes

```bash
gh pr checks <PR> --watch
bash "<skill-dir>/gnadd.sh" quickfix merge <PR>
```

It merges only if the check named `test` passed.

- `QF_CHECKS_PENDING` or `MERGEABILITY_UNKNOWN`: wait and rerun.
- `QF_CHECK_FAILED`: stop and discuss. Never wave past it.
- `QF_NO_CHECKS` or `QF_CHECK_NOT_FOUND`: say nothing recognizable checked
  this PR. Rerun with `--no-check` or `--check <name>` only on the user's
  explicit word.
- `PR_CONFLICTING`: the user resolves it.

## 6. Clean up

```bash
bash "<skill-dir>/gnadd.sh" sync-main
bash "<skill-dir>/gnadd.sh" cleanup <PR> quickfix/<slug>
```

Report the PR, the merge commit (`git revert <hash>` undoes it), and that
`main` is synced. Then hand back to what the user was doing.
