# Ship

Finish an issue: check the work against its criteria, open the PR, merge on
the user's word, close the record, clean up. No commit, PR, or merge happens
without the approval named below.

Any `state=` not explained here: read [halts.md](halts.md) and settle it with
the user before going on.

## 1. Find the issue

```bash
bash "<skill-dir>/gnadd.sh" state --no-fetch
```

- `issue=<N>`: that is the one.
- On `main`, `master`, or a detached HEAD: stop. List `issue-*` branches, ask
  which to ship, and get onto it with `gnadd.sh start <N> <slug>`.
- On any other branch: ask the user to confirm it holds the work. Only then
  add `--any-branch` to `ship push` below.

## 2. Check the work

Read the issue (`gh issue view <N>`) and the real diff
(`git diff origin/main...HEAD`), then run the tests:

```bash
bash "<skill-dir>/gnadd.sh" test
```

Judge every criterion against the diff and what the software does, not your
memory of the session. A box already ticked is a claim, so check it again.
Report each as **met**, **not met**, **not verified**, or **descoped** with
the reason.

- Something is unmet: say so plainly. The user may choose to go on.
- Tests fail: stop and discuss.
- `NO_TESTS`: say nothing automated checked this, so the review before merge
  is the only safeguard.

If there are uncommitted changes, show them with `gnadd.sh changes`, never with
`git diff`, and open no file it lists as `held_back=`. Commit what the user
confirms,
with a conventional message ending `Closes #<N>`.

## 3. Push

```bash
bash "<skill-dir>/gnadd.sh" ship push
```

- `pr_exists=true`: resume with that PR at step 5.
- `pr_state=MERGED` or `CLOSED`: this branch had a PR already. Ask before
  opening another.
- Otherwise go on. Do not rebase: GitHub's squash merge handles it.

## 4. Open the PR

Put the user's word that the work is done on the record first, as typed. Skip
this on a branch that is not an issue branch:

```bash
bash "<skill-dir>/gnadd.sh" round feedback --feedback "<their words>"
```

(`FEEDBACK_RECORDED` or `NO_ROUNDS`: go on.)

Draft the PR and **show it for approval before creating it**. The title is
close to the commit summary. The body:

```markdown
<what was actually done, as behavior>

## Acceptance Criteria

| Criterion | Status |
|---|---|
| <criterion> | Met / Not verified / Descoped: <reason> / Changed: <to what, and when> |

## Decisions & Divergences

<choices a reader would not guess, descopes, follow-ups. Omit if none>

## Test Plan

- [ ] Automated tests pass (<command, or "none configured">)
- [ ] A human checked the PR against the goal before merge

Closes #<N>
```

Create it with `gh pr create --title "<title>" --body-file <path>`. Take the PR
number from the URL it prints, since it is not the issue number. Give the user
the PR link and the link to its changes (`<PR url>/files`).

## 5. Merge, only if they say so

```bash
bash "<skill-dir>/gnadd.sh" question list
bash "<skill-dir>/gnadd.sh" ship status <PR>
```

Name any open question on this issue or PR: merging hides it. Then:

| Reported | Do |
|---|---|
| `MERGEABLE` and `checks=pass` | Ask whether to merge or leave it open |
| `mergeable=UNKNOWN`, `checks=pending`, `checks=not_started` | Wait (`gh pr checks <PR> --watch`), then look again |
| `mergeable=CONFLICTING` | Do not offer the merge. The user resolves conflicts, never you |
| `checks=failed` | Name the red check, stop, and discuss. Merging anyway is the user's decision, said out loud |
| `checks=none` | Say nothing automated checked this PR. Merging needs the user to accept that |

Give the changes link again when you ask. How they check the PR is up to them.
Do not let "merge now" become a reflex, and never add `--no-check` on your own:
it records that the user accepted a missing or failed check.

Only when the user says to merge:

```bash
bash "<skill-dir>/gnadd.sh" ship merge <PR>
bash "<skill-dir>/gnadd.sh" sync-main
```

`parked=true` is fine: another folder holds `main`. On `DIVERGED_MAIN`, stop
and offer `gnadd.sh doctor`. **Never run `git reset` on `main`**, for any
reason.

If they leave the PR open, stop here. `/gnadd ship` on this branch picks up at
this step later.

## 6. Close the record

Always fetch the current text right before editing, change only what is named
here, and send the file back. An old copy would wipe out other people's edits.

- **Issue:** tick the criteria that were met, and append `## Resolution` with
  the PR link, the merge commit (`main_commit` from `sync-main`), and a line
  for each unticked criterion saying why the issue still closed.
- **PR:** make the criteria table and test plan match what was verified.

```bash
gh issue view <N> --json body --jq .body > "$TMPDIR/issue-<N>.md"
# edit the file, then:
gh issue edit <N> --body-file "$TMPDIR/issue-<N>.md"
```

```bash
gh pr view <PR> --json body --jq .body > "$TMPDIR/pr-<PR>.md"
# edit the file, then:
gh pr edit <PR> --body-file "$TMPDIR/pr-<PR>.md"
```

## 7. Clean up

```bash
bash "<skill-dir>/gnadd.sh" cleanup <PR> issue-<N>/<slug>
bash "<skill-dir>/gnadd.sh" phase status
```

`cleanup` deletes the branch only after GitHub confirms the merge. On any halt
nothing was deleted: never delete around it.

If a phase is open with `open_issues=0`, say so and ask whether it is done.
Closing it is the user's act. When they say so and give their verdict:

```bash
bash "<skill-dir>/gnadd.sh" phase close "<title>" --verdict "<their words>"
```

Open the next one (`phase open "<title>" --description "<what it is trying to
find out, and what ends it>"`) only if they ask.

Report what shipped, what was cleaned up, and the merge commit, which undoes
the whole thing with `git revert <hash>`.
