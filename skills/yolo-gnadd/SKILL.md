---
name: yolo-gnadd
description: >-
  Autonomously run the full GNADD loop on one already-decided unit of work:
  an open issue number (issue loop) or a trivial-change description (quickfix
  flow), end-to-end through merged-on-main, synced, and cleaned up, with no
  human intervention unless a real blocker halts it. Includes an independent
  review pass on the PR before merging. Use when the user says yolo, wants an
  issue or quickfix taken all the way to merged without further prompts, or
  delegates a decided piece of work end-to-end.
disable-model-invocation: true
---

# YOLO

Run one decided unit of work through the whole loop — no mid-loop prompts.
The consent being delegated is the *gates*, never the *what*: YOLO only ever
executes an existing open issue or an explicitly described trivial change,
and never chooses its own work. One invocation = one issue or one quickfix.

**What this trades, honestly:** the human's pre-merge check on the PR is
replaced by (a) the pre-approved spec as the contract, (b) an independent fresh-context
review pass, (c) the CI gate, and (d) post-merge revertability via the squash
commit. The run ends with a report built for skim-and-revert.

## Invocation Is The Consent

This skill must only run when explicitly invoked (`/yolo-gnadd <N>` or
`/yolo-gnadd <description>`). Never auto-invoke it; `disable-model-invocation`
is set, and if it is somehow entered without an explicit invocation, stop and
ask.

## No Loop Knowledge Lives Here

This skill deliberately contains **no branch, commit, PR, or merge mechanics**.
Each phase below is executed by loading the named step of the gnadd skill — installed
alongside this one (e.g. `../gnadd/steps/start.md` relative to this
skill's directory) — and following it faithfully, with only the specific gates
listed below auto-approved. When a step says to read another file, such as
`halts.md`, read it. If a step file is missing, stop: this skill needs the `gnadd`
skill beside it. An update from v0.6.0 or earlier leaves it out, so give the
user these steps: https://github.com/AlexHagemeister/gnadd/blob/main/CHANGELOG.md#upgrading-from-the-separate-skills
Do not reconstruct a phase from memory — an improvised loop is exactly what this design exists to
prevent, and the trace (below) will show the gap.

## Read The Hub First

Read `../gnadd/SKILL.md` before any phase. Its "True in every step" rules apply
to the whole run, except at the gates approved below, and `<skill-dir>` in a step file means that folder, not this
one. Typing `/yolo-gnadd` is the request, so its ask-first rule for steps does
not apply.

## The Receipt

Open the run by resetting the mechanics trace, using the script in the
gnadd skill's directory (`../gnadd/` relative to this one):

```bash
bash "<gnadd skill-dir>/gnadd.sh" trace reset
```

Every `gnadd.sh` subcommand any phase runs leaves a line in the trace. Half
of a run is `gh` the script never sees (PR create, checks, body edit, ready,
issue edit), so after each `gh` call a phase makes, record it:

```bash
bash "<gnadd skill-dir>/gnadd.sh" trace note gh <subcommand and flags>
```

The closing report includes `trace show` output verbatim. **Honesty rule:**
before reporting, compare the trace against the phases actually claimed; if
expected steps are missing (a phase went around the script, or a `gh` call
has no note), say so explicitly in the report. Never present such a run as
clean.

## Mode Selection

- **Open issue number** → issue loop (phases 1–8).
- **Trivial-change description** → quickfix flow: load `../gnadd/steps/quickfix.md`
  and follow it with its PR-approval gate auto-approved (that gate already
  authorizes the merge), creating its PR as a **draft**. Guard refusals and
  all `state=` halts remain hard stops. Before its merge step, run the CI
  gate (phase 5) and independent review (phase 6) against that PR; finalize
  the body (review record only — a quickfix has no acceptance criteria) and
  mark it ready per phase 7, then return to `/gnadd quickfix`'s own CI-gated
  merge step and close with the report (phase 8).
- Anything else (closed issue, ambiguous description, work that needs a spec)
  → stop; route to `/gnadd new-issue`. YOLO never invents scope.

## Issue Loop

**Phase 1 — Start.** Load and follow `../gnadd/steps/start.md`.
Auto-approved gate: plan approval (adopt the proposed plan as-is). All of its
step-2 conversations (dirty tree, diverged main, branch switches) remain hard
stops: those need a human. Two more of its gates: on a resume whose last
round has no feedback, skip the "Did you try it?" question and record
nothing (YOLO never runs `round feedback`, see phase 2). A plan that refines
or contradicts a criterion (its step 4) is a hard stop: the issue body
changes only on the user's word.

**Phase 2 — Implement.** Do the work per that plan and the issue's acceptance
criteria. If evidence emerges that the spec is wrong or the scope moved, stop
and escalate. Do not improvise scope autonomously. YOLO runs without rounds:
there is no one to try a preview or give feedback, so start's round loop
(step 6) collapses to one pass, its preview (6.3) is dropped, and each
checkpoint's round comment is posted with `--no-feedback "yolo run"`. YOLO
never runs `round feedback`, here or in phase 4, so that flag is always
right. The one exception is feedback a human session already put on the
record: then checkpoint's "already recorded" rule applies and the
first checkpoint passes no feedback flag.

**Phase 3 — Commit.** Load and follow `../gnadd/steps/checkpoint.md`.
Auto-approved gate: staging confirmation (stage what the plan produced;
flagged-file warnings — credentials, logs, scratch files — remain hard stops).

**Phase 4 — Ship as draft.** Load and follow `../gnadd/steps/ship.md`
through its verification, test, push, and PR-creation steps, stopping before
its merge gate. Skip its `round feedback` call: no user words brought the
run there. Auto-approved gate: PR-draft approval. One overlay: create
the PR as a **draft** — verification is not finished yet, and draft status
makes a premature merge impossible. The creation body is a working summary;
the complete record lands in phase 7's single write. Draft status may also
suppress bot reviewers (CodeRabbit skips drafts), and a bot check that
reports green is not evidence that a review happened: phase 6 is the review.
Any `state=` halt is a hard stop, as that step specifies.

**Phase 5 — CI gate.** Cheap signals before expensive ones: wait for the
draft PR's checks with `gh pr checks <PR> --watch`, then read
`gnadd.sh ship status <PR>` from the gnadd skill's directory.
`checks=pass` → phase 6. `checks=pending` or `checks=not_started` → CI has
not finished (or not reported yet). Wait with `gh pr checks <PR> --watch`
and read `ship status` again. `checks=failed` → fix within the self-repair
budget: fix, re-run the project tests, commit through phase 3 (so an issue
fix gets its round comment), re-push, and wait for CI again. The re-push is
`gnadd.sh ship push` from the gnadd skill's directory in the issue
loop (the same push its push step ran in phase 4, which handles an existing PR).
In quickfix mode it is `gnadd.sh quickfix ship` from the gnadd skill's
directory, so the guard runs again on the grown diff, and a `TOO_BIG` or
`PROTECTED_PATH` there is a hard stop. `checks=none` is a hard
stop in YOLO: nothing automated verified the head, and `--no-check` is never
YOLO's to add. `ship status` halting `PR_NOT_FOUND` is a hard stop.
The merge in phase 7 re-runs this gate inside the script (`ship merge`
refuses unless every check passed), so a wait skipped here halts there.
Never spend review effort on a head CI has not validated.

**Phase 6 — Independent review.** Runs only against the CI-green head: give
a **fresh-context reviewer** only the spec (the issue body, or in quickfix
mode the stated trivial-change description) and the diff (`gh pr diff`),
never this session's reasoning. Use a subagent where the platform supports
one; otherwise perform a deliberate self-review pass restricted to spec +
diff, and say which mode ran. Triage findings: worthwhile → fix, re-test,
commit and re-push exactly as phase 5 does (`quickfix ship` in quickfix mode), and CI must return green
(same budget); dismissed → record why. A test-shaped finding (a new test or
assertion) counts only after it has been shown failing on the pre-fix head.
A test that passes before the fix proves nothing, and a false-pass test (one
that cannot fail, such as a `!`-prefixed line under `set -e`) is itself a
finding to fix. Every finding and its disposition goes into phase 7's body
write under **## Autonomous review**.

**Phase 7 — Finalize and merge.** In one write, update the PR body with the
acceptance-criteria table and the **## Autonomous review** record, then mark
the draft ready. Leave ship's "A human checked the PR against the
goal before merge" checkbox unticked, with a note beside it pointing at the
review record: no human checked this PR, and the body must say so. Resume
`../gnadd/steps/ship.md` at its merge gate with the merge
confirmation auto-approved — **except**:

- If the diff touches `bin/`, `scripts/`, `.github/`, or any `gnadd.sh` copy,
  stop at the merge gate and hand the merge to the human. Autonomy must not
  self-modify its own rails; everything through PR + review still runs.
- CI newly red at this gate: back to phase 5 if self-repair budget remains,
  otherwise hard stop. `CONFLICTING` and every other `state=` halt: hard
  stop, as that step already specifies.

After merge, complete that step's record sync and cleanup. Its phase-close
prompt is not YOLO's to answer: closing a phase is a human decision, so skip
it and, if the milestone has no open issues left, say so in the report.

**Phase 8 — Report.** After merge + record sync + cleanup, report:

- Merged PR URL and merge-commit hash (`git revert <hash>` = whole-change undo)
- Review summary: findings, dispositions, and which review mode ran
- The loop trace (`trace show`), with any gaps called out per the honesty rule

## Self-Repair Budget

CI failures (phase 5) and worthwhile review findings (phase 6) share at most
**2** fix → re-verify → re-push rounds across the whole run. One round is one
re-push, however many fixes it bundles. Count the round when the push
happens, not per finding. After that,
escalate with: what failed, what was tried each round, and current branch/PR
state. Unbounded retry loops are how autonomous runs drift; the budget is the
leash.

## Escalation

A halt is the system working. When escalating, leave everything in place (the
branch and PR are the recoverable state), summarize precisely, and hand back
to the human. When the stop is a question for the human (the spec looks
wrong, the scope moved, a choice only they can make), put it on the record
before the run ends, on the PR if one exists and on the issue otherwise,
addressed to the person who invoked the run:

```bash
bash "<gnadd skill-dir>/gnadd.sh" question ask --to <login> --on <PR or issue> --question "<one line>" --options "<the choices>" --recommend "<the one you would take, and why>"
```

The answer can then arrive in the thread while no session is running, and
the next `/gnadd prime` lists it as answered. If `question ask` halts
(`../gnadd/steps/questions.md` names each state), put the question and the halt
in the closing report instead. `ASSIGN_FAILED` means the question is
already posted: do not re-ask. Never work around a `state=` halt, never resolve conflicts
autonomously, never `--no-check`, and never relax the guard or the protected
paths — those decisions belong to the human in every mode, YOLO included.
