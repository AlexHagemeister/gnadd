# Start

Set up work on an issue, agree a plan, then build in rounds. Change no files
and do not explore the code in depth until the user approves the plan.

## 1. Find the issue

`gh issue view <N>`, or match the user's description against
`gh issue list --state open`.

- Several could fit: show them and ask. Do not guess.
- None fits: say so, and ask whether to list open issues or write a new one.
- It is closed: ask whether to reopen it or whether they meant another. Go no
  further until they answer.

## 2. Check the ground

```bash
bash "<skill-dir>/gnadd.sh" state
```

Settle these with the user before touching branches:

- **`main_state=diverged`:** raise it now and point to `gnadd.sh doctor`.
- **On another issue's branch**, even a clean one: confirm the switch.
- **Uncommitted changes** (`tree=dirty`): ask how to handle them.
  - On a work branch: commit them there (best, since a commit is visible and
    recoverable), or abort. Stash only if the user asks for it.
  - On `main`, no branch for this issue yet: carry them onto the new branch
    with `--carry`, once the user agrees. Never commit them to `main`.
  - On `main` with a branch for this issue already, or on a detached HEAD:
    offer a supervised stash (`git stash push -u`, start, `git stash pop`), or
    abort. If the pop conflicts, stop and report. Do not resolve it.

## 3. Get on the branch

```bash
bash "<skill-dir>/gnadd.sh" start <N> <slug>
```

`<slug>` is short kebab-case from the title. Add `--carry` for the agreed
rescue from a dirty `main`. Add `--from <branch>` to turn a rescued or refused
branch into this issue's branch with its commits. To throw such a branch away
instead, follow the last section of [halts.md](halts.md). Never delete one
yourself.

Any `result=` means you are on the branch: `created`, `resumed`,
`created-carry`, or `created-from`. `base=origin/main` means another folder
holds `main`, which is fine. `setup=ran` means a new worktree was prepared.
`SETUP_NEEDS_APPROVAL` means it was not: the branch's setup command is not the
one on `main`. Show the user the whole command and ask. Never approve it
yourself.

Any `state=` stops the work here. Read [halts.md](halts.md), settle it with
the user, and do not go on to a plan until it is settled.

## 4. Summarize the spec

Give the problem, outcome, acceptance criteria, and constraints in brief. The
criteria are what `ship` checks against. Mention issues it refers to, but do
not fetch them unless asked.

If your plan would change or contradict a criterion, say so before asking for
approval. Only with the user's agreement, edit the issue so it says what will
be built, and add a dated comment saying why, whose first line is exactly
`<!-- gnadd:note -->`.

## 5. Propose a plan, then stop

**New branch:** a few ordered steps that lead from the criteria to done. The
issue is enough to plan from.

**Resumed branch:** read the record first:

```bash
bash "<skill-dir>/gnadd.sh" round list
git log --oneline main..HEAD
git diff --stat main...HEAD
```

Say what the last round changed, what the user said about it in their words,
and which criteria are left. If that round has no feedback on the record, ask
one question before proposing anything ("Round N is on the record with no
feedback. Did you try it?") and record the answer with `round feedback`. If
`rounds=0`, say the branch has code but no round trail.

Ask whether the plan is right, whether you misread the intent, or whether they
want another approach. **Wait for a clear go-ahead before you change any file.**

## 6. Build in rounds

Passing tests end a round, not the issue. Each round:

1. **Build one slice** of the plan. If something you learn changes the scope or
   approach, stop and ask.
2. **Checkpoint it.** Read [checkpoint.md](checkpoint.md) and follow it.
3. **Give them something to try**, not a diff. Find the preview line:

   ```bash
   grep -h '^Preview launch:' CLAUDE.md AGENTS.md 2>/dev/null | head -1
   ```

   Start it in the background, check that it serves, and give the link. Leave
   it running while they try it, and stop it before `ship`. If there is no
   line, or it says `(none yet`, say so and ask how they want to try it.
4. **Ask for feedback, and whether to do another round or ship. Wait.** Record
   what they say at once, as typed:

   ```bash
   bash "<skill-dir>/gnadd.sh" round feedback --feedback "<their words>"
   ```

   (`--feedback-file <path outside the repo>` for longer text,
   `--no-feedback "<reason>"` for none.) `FEEDBACK_RECORDED` means it is
   already there. `NO_ROUNDS` means checkpoint first.

Say each time what is done, what was verified, and what is left. Never start
`ship` yourself: the user says when the work is done.

To ask someone who is not in this chat, to leave a question waiting on GitHub,
or to record an answer to, act on, or close one, read
[questions.md](questions.md).
