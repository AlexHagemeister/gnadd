# GNADD: Git-Native Agent-Driven Development

A lightweight project-management workflow where GitHub Issues, branches, PRs, and
git history are the **sole** system of record. No external trackers, no markdown
task files. Issues capture intent (behavioral specs), PRs capture outcome, and a
coding agent handles the git mechanics through a set of skills.

This document is the canonical description of the workflow. Parts 1–3 are the
user's guide. Start there, and come back for refreshers. Part 4 is the reference
model. Part 5 records the design decisions and their rationale. The skills are the
executable spec: when this doc and a skill disagree on a mechanical detail, **the
skill wins** and this doc should be corrected.

---

## How this doc relates to the skills

| Layer | Lives at | Authoritative for | Edited by |
|---|---|---|---|
| **Script** | `bin/gnadd` (canonical); bundled into the `gnadd` skill as `gnadd.sh` by `scripts/build.sh` | The git mechanics themselves: every sequence, guard, and halt, enforced in code | The agent, with the maintainer; verified by `test/run.sh` |
| **Skill** | `skills/gnadd/` in this repo: `SKILL.md` and one file per step | Judgment and conversation: the gates, questions, and interpretation around the script | The agent, with the maintainer |
| **Skill (installed)** | Agent skills dir via `npx skills add`, or the Claude Code plugin cache via `claude plugin install` | Runtime copy your agent loads (the script travels inside it) | Install once, then refresh per install path. GitHub installs: `npx skills update` in the matching scope. Local-checkout installs: `scripts/sync.sh`. Plugin installs: `claude plugin marketplace update gnadd`, then `claude plugin update gnadd@gnadd` (see /gnadd help's Install & Update) |
| **This doc** | `GNADD.md` in this repo | The model, the rationale, and how to drive it | The agent, with the maintainer |
| **Conventions file** | `CLAUDE.md` or `AGENTS.md` in the project, written by `/gnadd setup` | Telling the agent the repo runs GNADD, to use the skill for its git and GitHub work, and how to launch a preview | `/gnadd setup` (once per repo, safe to rerun) |

**Distribution channel:** `main` is the channel for both install paths. The
skills CLI installs from the default branch and cannot pin tags, and the
plugin marketplace entry points at `main` to match, so the loop keeps `main`
always-releasable and tags mark tested snapshots. `gnadd version` therefore
reports a release *baseline*, not an exact release: an installed copy may
include changes merged after the stamped version.

The script carries the mechanics; the skills carry the judgment around them. This
doc deliberately does **not** restate either, because that would create copies that drift
apart. It concentrates on the things code can't hold: the model, the human's role,
and the reasoning behind the design. When this doc and a skill disagree on a
mechanical detail, the skill wins; when a skill and the script disagree, the
script wins, because it is the layer with tests.

---

## The model in three sentences

GitHub is the entire project-management system: **issues** say what to build,
**branches** are where work happens, **PRs** record what shipped. You don't need
to know git: the skills run every git operation and stop to ask you
whenever a decision matters. Your job is to describe work well, answer the skills'
questions deliberately, and check that each PR does what you meant before you
merge it.

**Prerequisites:** [Claude Code](https://claude.com/claude-code) with GNADD
installed (the README has the routes),
the GitHub CLI (`gh`) installed and authenticated, and a GitHub account.

**Install skills:** see [README.md](https://github.com/AlexHagemeister/gnadd/blob/main/README.md).

---

## Part 1: Starting a Project

### The rule that sorts your old habits

If you're coming from a spec-plus-markdown-task-list workflow, one rule decides
what survives:

> **Files that *describe* stay. Files that *track* go.**

The whole reason this workflow exists is that mutable state in markdown
(checkboxes, statuses, "current progress" notes) goes stale and quietly poisons
agent context. Stable reference text the agent merely reads has none of that
problem. Applied to the usual kit:

| Old artifact | Fate | Where it went |
|---|---|---|
| Task list (`tasks.md`, `TODO.md`) | **Gone, fully** | The GitHub issue list *is* the task list. Adding a task is `/gnadd new-issue`; seeing the list is `/gnadd prime`; "in progress" is a branch existing; "done" is a merged PR. Task state is a side effect of doing the work, not a separate bookkeeping chore. |
| Progress / session-state file | **Gone, fully** | Git itself. Commits are save points, the branch tells you what's mid-flight, and `/gnadd prime` reconstructs "where was I" from reality instead of from a note that may or may not reflect it. |
| Decisions file (`decisions.md`, ADRs) | **Mostly gone, relocated** | Decisions made *while implementing* go in the PR body for that work, permanently attached to the exact change they explain. Scope decisions ("we're deliberately not doing X") go in the issue's Constraints/Non-goals section. The rare cross-cutting decision no single PR owns can live in VISION.md's Core, if it is an invariant, or in the README otherwise. |
| Spec / PRD / implementation plan | **Replaced by `VISION.md`** | Project-level intent lives in one document: what is true no matter what gets built, what the project could become, and where the open tensions are, each marked by how committed you are to it. It is describe-content in the strict sense: nothing in it has a status or an order, so nothing in it goes stale as a side effect of work, and it never records which parts are satisfied. The README shrinks to run instructions and a pointer to it. See "The intent document" below. |

A project-conventions file (`AGENTS.md`, `CLAUDE.md`, agent rules) is also fine to
keep. It's read-only orientation, not state.

And when you're unsure about any file:

> **Would the agent need to keep this up to date?** If yes, it shouldn't exist:
> that state has a home in GitHub. If the agent only ever reads it, it's harmless.

### What about the design phase?

Do the upfront thinking in conversation with the agent, and let its output be
VISION.md, not a requirements document or an implementation plan.

The reason is what plans do to agents. A spec, a PRD, or a plan written ahead of
the code bakes in design and implementation calls that need to be made later,
against the real codebase. The failure is always the same: partway through, a
package does not fit or does not do what it seemed to, and the agent builds
elaborate workarounds to keep the plan intact instead of concluding the tool is
wrong. Once the pivot happens, everything downstream of it in the plan is invalid.
The fix is not "no plans." It is to implement from intent, with iteration,
feedback, and testing at every stage, and to fix in writing only what a surprise
cannot falsify. That is what VISION.md holds.

A requirements.md is no longer a sanctioned phase artifact. If ideation produces
one, distill it: what survives the admission test below goes into VISION.md, the
first actionable slices go into issues, and the file is deleted. What stays
forbidden is the *maintained* design document, one the agent is expected to keep
current as the project evolves. That's a tracking file in disguise.

### The intent document: `VISION.md`

One file at the repo root holds the project-level intent. Agents read it at
orientation, issues cite its invariants, and an implementation that fights one
stops rather than working around it.

**The admission test for a line.** A sentence belongs in VISION.md if no
plausible implementation surprise would make you rewrite it. This is the
describe-versus-track rule applied at the sentence level.

**The shape.** Three sections, in this order:

- **Core.** What is true no matter what gets built. The experience at the
  center, the invariants numbered with their reasons attached, the non-goals,
  and the constraints reality imposes that the vision bears on. Core stays
  short.
- **Possibility space.** Everything else from the brain dump: directions it
  could go, alternatives, things that might be great. It can be long, loose,
  and contradictory. Its header states that nothing in it is a commitment and
  that a thread is pulled into an issue when it is time. The modality lives in
  the verbs ("could", "one direction", "alternatively"). Pulling a thread into
  an issue is the act of commitment, so this section is never a backlog.
- **Open tensions.** Places where possibilities fight each other, or where you
  do not know yet. Named, not resolved, so an agent stops there instead of
  picking a side.

There is no rule against describing features. The line between "a feature" and
"part of the experience" does not exist cleanly, so write in whatever shape is
natural and let the section, not the sentence type, carry the commitment level.

**What stays out.** The decided how: library choices, file layout,
architecture. And anything that carries a status, an order, or a plan. Those
have homes in the loop (PR bodies, issues, milestones) and rot here.

**The operating clause.** The file says this in its own words, and agents
follow it: when an implementation choice fights an invariant, stop and surface
it rather than working around it. When a tool turns out not to fit, drop the
tool, not the invariant.

**Language.** Declarative present tense. Never "should" or "will." Invariants
numbered so issues can cite them ("serves invariant 3"). Plain words for a
reader with zero context.

**Authorship.** The agent writes and revises VISION.md through conversation and
interview with you. The words are yours, confirmed by you, whoever types them.
Nothing enters Core that you have not confirmed as true no matter what gets
built.

**How the loop uses it.** `/gnadd setup` writes and revises the file through
the interview. `/gnadd prime` reports that VISION.md is present and
summarizes Core. `/gnadd new-issue` offers to cite the invariant an issue
serves. Neither is required: a project without VISION.md works exactly as
before.

**Open: how Core changes.** Whether an edit to Core routes through an issue and
PR (so the rationale lands in the record) or is made in conversation and
committed directly is undecided. Until it is, pick per change and say which you
did.

### Where the higher-order requirements live

Project-level requirements feel like one thing but are two, and the traditional
PRD rots because it fuses them:

- **The statements** are describe-content: they change rarely, by deliberate
  human decision. The invariants live in VISION.md's Core. Phase-level
  done-criteria ("this phase ends when you have used it and ruled") do not
  belong in VISION.md, because they carry a status. They live in the
  **phase**: one open GitHub milestone whose description says what the phase
  is trying to find out and what ends it. Issues attach to it. `/gnadd prime`
  reports it, `/gnadd new-issue` defaults new issues into it, and
  `/gnadd ship` notices when it empties and asks whether the phase
  is done. You close it, with a verdict, and open the next one after. No due
  dates: a phase ends on your ruling, not on a date. Phases are opt-in; a
  project with no milestones works exactly as before.
- **The satisfaction state** (which statements are true yet) is track-content:
  it changes constantly as a side effect of work. It is **never stored in a
  file**. It's derived from the issue and PR record, and from the phase's
  open and closed counts when one is in use.

When an invariant itself changes (a pivot, a descope) the change is a
deliberate human act, and how it is recorded is the open question named above.
VISION.md only ever states current truth; the history of how the truth changed
lives where all decision history lives: in merged PRs and closed issues.

### The startup sequence

1. **Create the repo on GitHub first.** Remote, `main` branch, `gh` authenticated.
   The workflow assumes GitHub exists from minute one, so there's no offline phase.
2. **Ask `/gnadd setup` to turn on the workflow.** It turns on the server-side rails and writes the
   conventions file. The rails (`gnadd.sh init` underneath; add `--ci` for a
   minimal test workflow) make GitHub itself enforce the two most important
   invariants, not anyone's discipline: merges are squash-only with the PR body
   as the commit message, merged branches auto-delete, and a ruleset on `main`
   requires a PR and blocks force pushes and deletion. After this, the worst
   case for most mistakes is an error message, not lost work. (Default keeps an
   admin bypass as a solo escape hatch; `--strict` removes it.) The conventions
   file (`CLAUDE.md` or `AGENTS.md`) tells the agent the repo runs GNADD, to use the
   skill for its git and GitHub work, and how to launch a preview (`Preview launch: <command or URL>`, the
   one fact the round loop needs). It is a pointer, never task state, and the
   skill is safe to rerun. It can also carry how to make a fresh worktree
   runnable (`Worktree setup: <command>`), since a linked worktree holds only
   what git tracks. `start` runs that command once, the first time an issue
   starts in a linked worktree, and a failure halts before any code is
   written. GNADD knows nothing about env files or package managers: the line
   names a command the project owns. Setup beyond one simple command belongs
   in a project script that CI also runs, so it fails loudly when it goes
   stale. Init's own files reach `main` the way every change does: the skill
   lands them through a PR (`gnadd.sh init land`), never a direct commit.
3. **Write `VISION.md` in conversation**, also through `/gnadd setup`. Brain-dump the
   idea to the agent and let it write the document in the shape above, in your
   words, confirmed by you. It closes by offering to open the first phase (see
   "Where the higher-order requirements live"). The README is run instructions
   and a pointer to VISION.md. Resist putting anything with a status, an order,
   or a plan in either.
4. **Capture the first few issues with `/gnadd new-issue`**, and here's the habit change
   that will feel most wrong at first: *don't* front-load the whole backlog the way
   you'd write a full `tasks.md`. Write the first three or four vertical slices and
   stop. Issues are cheap to add at any moment (`/gnadd new-issue` works mid-conversation
   and mines the discussion), and a 30-issue upfront breakdown is just your old
   speculative task list wearing a new costume. Half of it will be wrong by issue
   six.
5. **Make the first issue a walking skeleton.** "Project runs end-to-end and does
   one trivial thing" is a legitimate vertical slice: repo scaffold, hello-world
   behavior, maybe deploy. It gets the loop turning immediately.
6. **`/gnadd start 1`** and you're in the development loop.

**Adopting GNADD on an existing repo?** First ask it to check the repo
(`/gnadd setup check this repo`). That changes nothing: it reviews context files
and workflow alignment, then proposes minimal fixes to capture as issues. Then
ask `/gnadd setup` to turn on the workflow.

---
## Part 2: The Development Loop

Every piece of work moves through the same five commands. With several issues
in flight, each one moves through them in its own folder (see "Two issues at
once" below).

### 1. `/gnadd prime`: start here when you pick up work

The session panel already shows the short version when a session opens. Prime is
the full report.

Read-only and always safe. It fetches the latest from GitHub and reports: what the
project looks like, what branch you're on, the open phase if there is one, open
issues, PRs in flight, what recently shipped. These things in its output deserve
attention:

- A **"main has diverged"** warning: stop and sort that out before anything else.
- A **stash warning**: you have invisible saved work; deal with it or it will be
  forgotten.
- **PRs awaiting review**: someone's waiting on you.
- **Who has each issue and how issues relate**: once any issue is assigned,
  each one shows its assignee or "unassigned", and yours are marked. An issue
  shows its open blockers, what it blocks, its parent or sub-issue
  progress, and the open PR that will close it. These come from GitHub's own
  links, never from issue text, and show only where they exist. gh too old to
  read the links gets a note saying to update it.
- **Open questions**: answered ones are ready to act on. Unanswered ones wait on
  the person named.
- **Folders**, if you use linked worktrees: each issue in flight and the folder
  that holds it, plus idle folders that hold no work. Keeping or removing an
  idle folder is your call.
- **Unpushed checkpoints**: commits that exist only on this machine until the
  next checkpoint or push.

### 2. `/gnadd new-issue`: when you have work to capture

The skill interviews you, one question at a time, until it can write the issue.
Your only job: describe **what** should happen and **why**: observable behavior,
not implementation. "Users can search and see results," not "build the search data
layer." If you catch yourself dictating *how*, the skill will redirect you; let
it. It will also flag when you're bundling several issues into one. Take the
split. It suggests the few open issues most likely to block the new one, be
blocked by it, or be its parent, and asks about each. The ones you confirm
become GitHub links on the issue. You approve the draft before anything is created.

### 3. `/gnadd start <N>`: when you're ready to work

It branches off main (off `origin/main` when another worktree folder holds
`main`), loads the issue as your working spec, and proposes an
ordered plan derived from the acceptance criteria. Review it (confirm, correct
intent, or redirect) before any implementation begins; say "go" when the plan
looks right. If you have uncommitted changes lying around, it stops and asks
what to do with them: **choose "commit" unless you have a specific reason not
to**: a commit is visible and recoverable; a stash is invisible and easy to
lose. If you already started editing files before remembering to run this
(everyone does), don't worry: it carries your changes onto the new branch safely.
The carry needs `main` checked out in this folder. A linked worktree folder
parked off `main` has no scripted carry yet, so there the skill halts rather
than move the edits.

After "go", the work runs in rounds, not in a straight line to a PR. The agent
implements a slice, checkpoints it, and hands you a running preview to try (the
project's `Preview launch:` line in its conventions file tells it how). You try
it and say what you think, and that drives the next slice. What you say lands
on the issue the moment you say it (`gnadd round feedback`), so a session that
stops there leaves nothing only in chat. The agent asks
whether to run another round or resolve, and enters resolve only when you say
the work is done. A branch that spans sessions picks up at the last round, read
from the round comments on the issue. The procedure lives in the skill.

### 4. `/gnadd checkpoint`: early and often while working

These are save points; they're cheap, and you can have many per issue. The skill
shows you what changed, flags anything suspicious (credentials, logs, scratch
files), drafts a message, and waits for your approval. You can also just say
"commit this" mid-conversation. On an issue branch each commit also posts a
round comment on the issue (see "Mid-work issue updates" below).

### 5. `/gnadd ship`: when the work feels done

The skill checks the actual changes against the issue's acceptance criteria and
tells you what's met, unmet, or descoped, and runs the project's test suite,
reporting results alongside. Don't wave past unmet items or failing tests
silently: either finish them or explicitly accept the gap. It then drafts the
final commit and a PR, and asks whether to merge.

If you leave the PR open instead of merging, that's fine: running
`/gnadd ship` on the branch later picks up at the merge gate automatically.
It will never try to create a second PR.

**This is the moment that matters most: check that the PR does what you meant
before you say "merge now."** AI-written changes read as confident and can hide
subtle errors, and the merge call is yours. How you check is your choice: the
criteria table, the test plan, CI, trying the running preview, asking an agent
or a review tool to review the PR, or reading the diff. An agent review is one
you ask for: only `/yolo-gnadd` runs a review pass of its own.

Two more habits at this gate:

- If you made a non-obvious decision during the work, put the *why* in the PR
  body. Chat evaporates; PRs are permanent.
- Note the merge commit hash it reports: that's your one-command undo for the
  whole feature if it ever comes to that.

After your go-ahead it merges, syncs the issue checkboxes, cleans up the branch,
and reports back. In a linked worktree folder that cannot hold `main`, it parks
the folder on `origin/main` (a detached HEAD) instead, and the folder itself
stays for you to keep or remove. Then `/gnadd prime` next session, and the loop continues.

### Mid-work issue updates: the round comment

Every checkpoint commit on an issue branch leaves one comment on the issue:
which round it closes, what changed, and the feedback from you that drove it,
in your words as typed. `/gnadd checkpoint` posts it through the script, which
pushes the branch first (so every checkpoint reaches GitHub) and numbers the
round from the comments already on the issue, never from memory. Only round
and feedback comments from the repo's owner, members, and collaborators
count, the same rule questions use.
Four things follow:

- **The trail survives the squash.** Main keeps only the PR body, so the
  commit messages vanish at merge. The comments stay on the issue, readable on
  GitHub, and a session resuming the branch reads them to pick up the loop.
- **Feedback is transcribed, and says so.** Only the agent can see the chat,
  so the comment labels the feedback block as transcribed by the agent. The
  script refuses an empty feedback text: a round with nothing from you is
  recorded as "none this round" with a reason, never left blank or invented.
- **Feedback lives in one comment.** The agent records what you say as soon
  as you say it (`gnadd round feedback`, its own comment on the last round),
  and the next checkpoint cites that comment instead of carrying the words
  again. A round with no feedback comment and no later round has no feedback
  yet, which a resuming session asks about rather than reading as silence.
- **Append only.** The issue body is never edited during work. Checking off
  acceptance criteria mid-work is not a thing anymore. `/gnadd ship`
  verifies every criterion against the actual diff at the end and ticks the
  boxes then.

### Questions on the record

A question the agent cannot settle itself does not have to wait in chat. The
agent posts it as a comment on the issue or PR it is about (`gnadd question
ask`), with the options and the one it recommends, and assigns that item to
the person who owns the call. A question with no related item gets an
ordinary issue of its own, labeled `question`. The person answers in the
thread, or in chat, where the agent records the answer on the same thread
and labels it as transcribed. Once the answer is acted on, the thread says
so, the assignment comes off if asking added it, and a question issue
closes. `/gnadd prime`
lists open questions with the answered ones first, read from the record, so
nobody has to tell a session what was answered. A `yolo-gnadd` run that
stops on a question leaves it there before it ends.

Only people the repo trusts can ask or answer on the record: the repo's
owner, members of the organization that owns it, and its collaborators
(GitHub's `author_association` of OWNER, MEMBER, or COLLABORATOR). Any of
them can answer any question, not only the person it is for. When the agent
and the person post through one account, that account is the owner or a
collaborator, so nothing changes. A bot's comment never counts, as before.
A comment from any other account still shows on the thread, and nothing
edits or deletes it, but it does not count: a question marker from an
outside account opens no question, and an outside reply answers nothing.
`gnadd question list` names each outside comment that would otherwise have
counted, with the item and the login, so the person can see it and decide
what to do. The note on an outside reply goes once the questions it would
have answered are closed.

### Two issues at once: one worktree folder each

Each issue in flight lives in its own folder, a linked git worktree. Run the
loop in each folder as usual, one session per folder. This section says what
the script does differently there, then what is not yet proven. Why it works
this way is in Part 5, "The loop works inside worktrees before it creates
them".

**Who makes the folder.** You or your agent harness. GNADD never creates or
removes a folder. For example, from the main checkout with `main` checked
out:

```
git worktree add --detach ../myproject-2
```

`--detach` leaves the new folder on no branch, at the commit `main` points
to, which is how the test suite makes its folders. Then open a session in `../myproject-2` and start an
issue there.

**What the script does differently in a linked folder:**

- `start` and `quickfix start` cut the new branch from `origin/main` when
  another folder holds `main`, and leave local `main` alone. The
  diverged-main halt still applies.
- After the merge, `sync-main` runs the same divergence check, then parks
  the folder: a detached HEAD on `origin/main`, reported as `parked=true`.
  Local `main` only moves in the folder that holds it.
- `cleanup` then deletes the merged branch and leaves the folder in place,
  ready for the next `start`.
- When a command needs a branch that another folder holds, it halts with
  `state=BRANCH_IN_WORKTREE` and names that folder in `worktree=`. Run the
  command from there. If that folder is gone, the halt gives the
  `git worktree prune` recipe.

**Parked and idle folders.** Both words come from `state`. Run in a folder
that is detached with no commits beyond `origin/main` while another folder
holds `main`, it prints `parked=true` for that folder. This is where
`sync-main` leaves a folder, and a fresh `--detach` folder reads the same.
For each other linked folder that is detached with no commits beyond
`origin/main`, has a clean tree, and is not mid-rebase or mid-bisect, it
prints `idle_folder=<path>`. It never lists the primary checkout or the
folder it runs in. `/gnadd prime` names each idle folder with the command
that removes it. A folder kept on purpose for the next issue is
listed too, because the script cannot tell a keeper from a leftover. Whenever
linked folders exist, `state` also prints `worktrees=N` and one
`in_flight=<branch> folder=<path>` line per issue or quickfix branch, so
`/gnadd prime` in any folder lists every folder's work.

**The `Worktree setup:` line.** A `Worktree setup: <command>` line in the
conventions file (`CLAUDE.md` or `AGENTS.md`) says how to make a fresh
folder runnable, and `/gnadd setup` offers to write it. `start` runs it once, the first time an issue starts in a
fresh linked folder, and prints `setup=ran`. It runs unasked only when the same
line is on `main`. Otherwise it halts with `state=SETUP_NEEDS_APPROVAL`, runs
nothing, and waits for the user to approve that exact command. A failure halts with
`state=SETUP_FAILED` before any code is written, and the next `start` in
that folder retries it. `quickfix start` does not run it. With no line,
nothing runs.

**Known limits:**

- **Carrying edits.** `--carry` works only on `main` and halts with
  `NOT_ON_MAIN` anywhere else. A folder that does not hold `main` has no
  scripted carry, so the skill halts rather than move uncommitted edits.
- **Ports and test data.** The script does nothing to stop two folders from
  using the same port or the same test data. PRs #119 and #120 left this out
  of scope.
- **Live GitHub.** PR #119 records that the two-folder run from `start` to
  `cleanup` ran against the test suite's `gh` stub, not real GitHub. PR #121
  and issue #126 record the same for the question commands.
- **Seen once** (#126): a harness's worktree folder inside the primary
  checkout made that checkout dirty, so `sync-main` halted until the folder
  was ignored locally.

### One agent orchestrating others

On #115 to #117, one session handed issues to builder agents and diffs to
reviewer agents, then decided what merged. That was one trial. GNADD has no
orchestrator skill. Whether it needs one is open question 5 on
[#118](https://github.com/AlexHagemeister/gnadd/issues/118), and whether
GNADD should make folders itself is question 4. This section does not
settle either.

**What the script provides:**

- **Questions on the record** (above). `question ask` posts a question on the
  item it is about, and `question list` reads open questions from the
  record, answered ones first. PR #121 records that these commands ran only
  against a stub or a fake `gh`, never live GitHub.
- **The trace.** Every script command except `trace` and `version` appends a line (time, command, exit
  status, branch) to `gnadd-trace.log` in that folder's own git directory,
  outside the tree. `gnadd trace show` prints it, and `gnadd trace note
  <text>` adds a line for a step the script did not run.
- **`state`.** From any folder it lists every branch in flight with its
  folder and names the idle folders. Its `parked=` line is about the folder
  it runs in.

**The sequence tried on #115 to #117 (one trial, not a rule).** The
maintainer approved the notes in words, as the agent recorded them in the
[orchestration comment on #118](https://github.com/AlexHagemeister/gnadd/issues/118#issuecomment-6761326963):
"Your notes on orchestration sound quite sensible. I approve." The same
comment calls it a first trial and records the sequence as:

1. The orchestrator read each PR writeup before any review, for intent and
   scope: did the PR build what the issue asks, stay out of neighboring
   issues, and not contradict a decision made elsewhere.
2. A fresh reviewer got only the issue and the diff, with none of the
   orchestrator's impressions.
3. The orchestrator sorted the review findings: must fix, belongs to a later
   issue, or collides with another builder's work.
4. After the fixes, the orchestrator checked the evidence (test output, CI
   status, files changed) before the merge decision.

Also tried once, with no recorded quote: models split by role, the reviewer
on the stronger model and builders on the cheaper one, a builder moving up
only after its PR failed review twice. On that one build, the review records
on PRs #119, #120, and #121 list each review round, and record that the
maintainer delegated each merge decision to the orchestrating agent, with no
human reading the diff.
Friction seen once in that build is listed on #126.

---

## Part 3: Rules of the Road

**When a skill stops with a warning, that's the system working, not breaking.**
The skills are built to halt rather than guess whenever git is in a state that
could lose work: a diverged main, a merge conflict, a pull that won't
fast-forward. When that happens: read what it tells you, pick from the options it
offers, and ask for an explanation if the options don't make sense.

Two things to never do:

1. **Don't let an agent talk you into an improvised fix** involving `reset`,
   `force`, or resolving a conflict "real quick." Those are precisely the
   operations this workflow exists to keep away from improvisation. A failure
   followed by a stop is the system working.
2. **Don't run raw git commands from outside the skills.** The server and script
   rails still stand, but the judgment gates don't. If something seems to need a
   git operation no skill covers, ask "is there a skill-shaped way to do this?"
   first. For recovering from a bad state, `gnadd.sh doctor` is the answer
   (see Recovery below).

**Merge conflicts** are rare and deliberately a human event: the agent will never
resolve one for you. Resolve it in GitHub's web editor, or ask for a step-by-step
walkthrough.

### Recovery: the sanctioned path out of a bad state

"Halt and don't improvise" only works as a policy if there's a vetted road back.
That road is `gnadd.sh doctor` (bundled in the `gnadd` skill). Run with no
arguments it diagnoses every known bad state and prints the one safe recipe for
each; it changes nothing on its own. The recipes:

- **Diverged `main`** (local commits origin lacks): `gnadd.sh doctor
  --rescue-main quickfix/<slug>` (or `rescue/<desc>`). It bookmarks the stray commits on a rescue
  branch, verifies the bookmark, then realigns `main` to origin, lossless by
  construction, and it never uses `reset`. You end up standing on the rescue
  branch, and doctor prints its three exits: with a `quickfix/<slug>` name,
  `/gnadd quickfix` ships it as-is, or open an issue and `gnadd.sh start <N>
  <slug> --from <branch>` renames it into the issue branch, or `gnadd.sh drop
  <branch>` discards it (it lists the commits and deletes only with `--yes`).
- **Stashed work you forgot about:** `git stash branch rescue/<desc>` turns the
  newest stash into a visible branch.
- **Dirty tree on `main`:** `/gnadd start` carries it onto a fresh issue branch.
- **Detached HEAD:** `git switch -c rescue/<desc>` makes the commits a real branch.
- **Leftover issue branches** from an interrupted cleanup: doctor identifies
  them; `gnadd.sh cleanup <pr> <branch>` deletes only after GitHub confirms the
  merge.
- **A worktree folder deleted by hand** (`finding=WORKTREE_FOLDER_GONE`): git
  still holds its branch, so no folder can check it out. `git worktree prune`
  releases it, then cleanup or drop the branch as usual.

Everything doctor does is additive: it creates branches, it never deletes or
rewrites. The one deleting exit, `drop`, is a separate command that shows what
it would lose and waits for the human's `--yes`. If a state falls outside this list, that's the moment to stop and ask
for help, not to accept an improvised `reset`/`force` fix.

### The short version

Prime first. Describe what, not how. Slice thin and don't front-load the backlog.
Commit often. Check each PR against the goal. Treat every skill warning as
real. Keep files that describe. Kill files that track. The rails catch nearly
every mistake you can make inside them. The one they can't catch is merging a
PR that does not do what you meant.

---

## Part 4: Reference

### The enforcement layers

Every invariant lives at the **lowest layer that can hold it**: the further down,
the harder the guarantee:

| Layer | Holds | Failure mode if bypassed |
|---|---|---|
| **GitHub server** (`gnadd.sh init`) | Squash-only merges, PR required on `main`, no force pushes, no branch deletion, auto-delete merged branches | Server rejects the operation |
| **Script** (`gnadd.sh`, bundled in skills, canonical `bin/gnadd`, tested by `test/run.sh`) | Working-tree protection before checkout, ff-only syncs, divergence halts, the CI gate before merge, cleanup that verifies the merge and the merged head, halts for a branch held in another folder, conflict refusal | Command exits with `state=<NAME>`. Nothing unsafe was done, and the state says what did happen |
| **Skills** | Judgment gates: scope questions, plan approval, staging choices, merge confirmation | Agent asks instead of acting |
| **Human** | The merge call: checking the PR does what was meant, by whatever review they choose | No layer below can catch this |

The script speaks a fixed protocol: `key=value` facts on success, `state=<NAME>`
plus context and exit code 2 whenever a human decision is needed. A `state=` halt
is the system working. The named states: `DIRTY_TREE`, `DIVERGED_MAIN`,
`FF_REFUSED`, `BRANCH_DIVERGED_FROM_REMOTE`, `ON_MAIN`, `DETACHED_HEAD`,
`NOT_ISSUE_BRANCH`, `NOTHING_TO_SHIP`, `PR_CONFLICTING`, `MERGEABILITY_UNKNOWN`,
`CHECKS_PENDING`, `CHECK_FAILED`, `NO_CHECKS`, `NOT_MERGED`, `UNMERGED_COMMITS`,
`DELETE_REFUSED`, `BRANCH_IN_WORKTREE`, `CHECKOUT_REFUSED`, `SETUP_FAILED`,
`SETUP_NEEDS_APPROVAL`, `DROP_NEEDS_CONFIRM`, `ITEM_CLOSED`, `QUESTION_UNANSWERED`, and rarer ones. The conversation for each state is in the
step that meets it, or in `steps/halts.md`.

### The skills

The table in [README.md](https://github.com/AlexHagemeister/gnadd/blob/main/README.md) is the one list: every step, how it is
invoked, and what it does. All of them live in one skill, `gnadd`. Its
`SKILL.md` is a short overview that sends the agent to one file per step, in
`skills/gnadd/steps/`. Every step that touches git runs its mechanics through
the bundled `gnadd.sh` script, never improvised commands. A step opens by name
(`/gnadd checkpoint`) or by plain request ("commit this"), and asking for it is
the go-ahead to begin it. A step that is the agent's own idea waits for a yes.
`yolo-gnadd` is a separate skill because it sets `disable-model-invocation:
true`, so it runs only when the user types it.

### The core principles

- **Issues describe *what* and *why*, never *how*.** Implementation decisions happen
  in conversation during work, not upfront in the spec. The exception is a Context
  section (orientation, not instructions).
- **Acceptance criteria are the definition of done.** They state observable conditions
  a reviewer could check *without reading the code*. They are written in `/gnadd new-issue`,
  surfaced in `/gnadd start`, and verified in `/gnadd ship`: the same contract,
  carried end to end.
- **Vertical slices over horizontal layers.** Each issue delivers a thin, end-to-end,
  observable behavior. "Users can search and see results", not "build the search
  data layer."
- **Context is loaded on demand, not speculatively.** `/gnadd prime` gives the map.
  `/gnadd start` gives the terrain. Source files are read when the work needs them.
- **The PR is the record of what actually shipped.** If the outcome diverged from the
  issue, the PR body says so. Implementation *decisions* belong here too: this is how
  reasoning made in chat survives into git.
- **The agent never silently loses commits, resets main, or resolves conflicts
  autonomously.** These are hard rules in the skills, not aspirations.

### The lifecycle

```
/gnadd prime            → orient: where things stand, what's behind, what's open (phase, questions, folders)
/gnadd new-issue        → capture intent as a behavioral spec + acceptance criteria, in the open phase
/gnadd start <N>  → branch off main (origin/main if another folder holds main), load the spec, propose plan, get approval
  …rounds: build a slice, /gnadd checkpoint (pushes, posts a round comment), try the preview, give feedback (recorded on the issue)…
/gnadd ship    → verify against criteria → tests → PR → check mergeability + CI → merge → clean up (a worktree folder parks) → ask if an emptied phase is done
/gnadd prime            → next session: your merged PR shows as shipped, pick the next issue
```

With several issues in flight, each runs this lifecycle in its own worktree
folder (Part 2, "Two issues at once: one worktree folder each").

### Branching and history model

- Branches are named `issue-<N>/<slug>` and are short-lived. A trivial change
  uses `quickfix/<slug>` (init's own files land on `quickfix/gnadd-init`), and
  a doctor rescue may sit on `rescue/<desc>` until it is renamed or dropped. A
  worktree folder between issues is parked on `origin/main` as a detached
  HEAD, on no branch at all. One branch per issue still holds with several
  issues in flight: each branch sits in its own folder, and git lets only
  one folder hold it (Part 2, "Two issues at once: one worktree folder
  each").
- Main moves forward by **squash-merge**: each issue becomes exactly one commit on
  main. After `gnadd.sh init`, this is repo policy, not convention: merge commits
  and rebase-merges are disabled, and the PR body becomes the squash commit's
  message, so the decision record lands in git history itself.
- There is **no local rebase** before merging (see Part 5 for why). GitHub computes
  mergeability; if a real conflict exists, it is handed to the user, never auto-resolved.
- Every merged PR is a rollback unit: `git revert <merge-hash>` undoes one feature.
  `/gnadd ship` reports that hash at merge time for exactly this reason.
- Merged branches auto-delete on GitHub; local cleanup is gated on GitHub
  confirming the merge.

### Commit message format

```
<type>: <concise summary>

<optional body>
Re #<N>      ← mid-work commits (a save point)
```

The final PR uses `Closes #<N>` instead of `Re #<N>`. Types: `feat`, `fix`, `chore`,
`docs`, `refactor`, `test`, `style`, `perf`, chosen from the actual change, not the
issue label.

### Behind vs. diverged (the one git concept worth internalizing)

The skills protect main aggressively, and they distinguish two states. Knowing the
difference will keep you from panicking at a normal message or ignoring a real one:

- **Behind** (safe, normal): origin has commits your local main doesn't; your local
  main has nothing extra. Right after every merge, your local main is behind by exactly
  the commit you just merged. A plain pull catches you up cleanly. No action needed
  beyond pulling.
- **Diverged** (dangerous, rare): your local main has commits that are *not* on origin,
  usually a sign something was committed straight to main or its history was rewritten.
  A plain pull can't reconcile this. The skills will **stop** and hand it to you
  rather than guess. If you see this, it's worth asking for help rather than
  improvising.

The skills watch for the dangerous direction specifically, at every point where they
touch main, and all pulls onto main are fast-forward-only. If a skill ever halts and
says main has diverged, that's the real thing. Don't wave it through.

### The mistakes the system catches (and the ones it can't)

Caught by the skills: you'll be stopped and offered a safe path, so these are
recoverable, not catastrophic:

- **Editing before starting the issue.** You open the project, change files while on `main`,
  then remember `/gnadd start`. The skill carries your changes onto the new issue branch
  rather than committing them to `main`. The most likely mistake, fully recoverable.
  The carry needs `main` checked out in this folder: a linked worktree folder
  parked off `main` has no scripted carry yet.
- **"Commit this" while on `main`.** `/gnadd checkpoint` stops and asks; it won't quietly put work
  on local `main`.
- **Running `/gnadd ship` on the wrong branch.** The skill verifies the branch before
  committing or pushing anything; from `main` it refuses outright.
- **A diverged `main`, however it happened.** `/gnadd prime`, `/gnadd start`, and `/gnadd ship`
  all detect it and stop; every pull onto `main` is fast-forward-only.
- **Reaching for a branch another folder holds.** With issues in parallel
  folders, a command that needs such a branch halts with
  `BRANCH_IN_WORKTREE` and names the folder, rather than fail silently.
  Port and test-data collisions between folders are not caught (Part 2,
  "Two issues at once: one worktree folder each").

Not catchable by skills: these live with you (though after `gnadd.sh init`,
the server catches the worst versions):

- **Merging a PR that does not do what you meant.** Checking it against the goal
  is still the load-bearing human habit (the criteria table, CI, the preview,
  an agent review, or the diff: the method is yours). Nothing below the human
  can replace it.
- **Running raw git commands outside the skills**, including ones an agent suggests
  mid-conversation. The script and server rails still stand, but judgment gates
  don't. If a git operation seems needed and no skill covers it, prefer asking
  "is there a skill-shaped way to do this?". For known bad states,
  `gnadd.sh doctor` is the sanctioned answer.
- **Approving an agent's improvised fix when a git command fails.** Failures inside
  skills are designed to stop and report. If an agent instead proposes a reset, a
  force-push, or on-the-fly conflict resolution, that is the moment to slow down. Those
  are exactly the operations this workflow exists to keep away from improvisation.
  (With the `init` ruleset in place, a force-push to `main` fails at the server
  even if approved.)

---

## Part 5: Design Decisions & Rationale

This is the anti-drift log. Each entry records a deliberate choice and why it was made,
so the reasoning doesn't evaporate and get "helpfully" reverted later. If you're about
to change one of these, read the rationale first: it may already address your concern.
Release-by-release history is in [CHANGELOG.md](https://github.com/AlexHagemeister/gnadd/blob/main/CHANGELOG.md); the reasoning behind
each choice lives here.

### Mechanics live in code, not prose (2026-07)
**Decision:** Every git sequence the workflow depends on moved from SKILL.md prose
into a single tested script, canonical at `bin/gnadd`, copied verbatim into the
`gnadd` skill as `gnadd.sh` by `scripts/build.sh` (so an installed skill is
self-contained), with `test/run.sh` failing if the copy drifts. Skills now hold
judgment and conversation; the script holds mechanics and halts with `state=<NAME>`
at every human decision point.
**Why:** Prose instructions are re-performed from memory by an agent on every
invocation. Each run is a fresh chance to typo, skip a step, or improvise a
variant, and none of it is testable. Code runs the same way every time, on any
agent, and every guarantee ("cleanup never deletes an unmerged branch") is now a
regression test rather than a hope. This is the same insight the workflow was
founded on, applied to its own safety layer: state belongs in git, not markdown;
invariants belong in code, not prompts.
**Rule:** never edit `skills/*/gnadd.sh` directly. Edit `bin/gnadd`, run
`scripts/build.sh`, and keep `test/run.sh` green. When a skill and the script
disagree on a mechanical detail, the script wins.

### Server-side rails via `gnadd init` (2026-07)
**Decision:** `gnadd.sh init` configures the repo itself: squash-only merges,
squash commit message = PR title + body, delete-branch-on-merge, and a ruleset on
`main` requiring a PR and blocking force pushes and deletion. Default keeps an
admin bypass (solo escape hatch); `--strict` removes it. The files init writes
itself (`AGENTS.md`, the CI workflow) land on `main` through `gnadd.sh init
land`: one commit on a `quickfix/gnadd-init` branch, a push, and a PR that the
normal merge gate decides, with no issue (2026-09, after a testbed run where
landing those two files cost a full issue loop).
**Why:** The two most dangerous outcomes (unreviewed work landing on `origin/main`
and history rewrites of `main`) were previously prevented only by agents following
instructions. The server can reject both outright, which converts a diverged local
`main` from "dangerous" to "unpushable" and makes squash-discipline a fact rather
than a convention. PR_BODY as the squash message also puts the PR's decision record
into git history itself, strengthening "the PR is the record."
**Note:** this supersedes the old habit of committing small doc fixes directly to
`main`. When the loop feels too heavy for a typo, the fast path is `/gnadd quickfix`
(one trivial change through a CI-gated PR, no issue). Build the fast path, don't
keep the side door.

### Doctor is the sanctioned recovery path (2026-07)
**Decision:** `gnadd.sh doctor` diagnoses the known bad states (diverged main,
stashes, dirty main, detached HEAD, leftover branches) and offers exactly one
vetted recipe per state. Its only mutating action, `--rescue-main`, bookmarks the
stray commits on a rescue branch, verifies the bookmark, steps onto it, and moves
the `main` ref back to origin with `branch -f`, additive at every step, no
`reset`, no force-push, nothing deleted.
**Why:** The old rule was "halt and don't let the agent improvise," with no
sanctioned path out, so the actual behavior at halt time would have been exactly
the improvisation the rule forbids. A recovery tool written and tested while calm
beats a recipe invented mid-incident. The "never reset main" hard rule stands
unchanged; rescue-main achieves realignment without any history-destroying
operation.

### No local rebase before merging
**Decision:** `/gnadd ship` does not rebase the issue branch onto main. It pushes,
opens a PR, and lets GitHub's squash-merge apply the work as one commit on current main.
Conflicts are detected via `gh pr view --json mergeable` and handed to the human.
**Why:** Squash-merge already produces one commit per feature on top of latest main, so
a local pre-rebase is largely redundant. Rebase is the single most dangerous git
operation to hand an agent: it rewrites history and forces a force-push, which is the
exact class of operation behind an earlier incident where an agent reset main and
dropped a commit. For a small repo, the benefit of rebase (strictly linear,
bisect-grade history) is almost never cashed in, while the risk is constant.
**Reversible:** If the repo grows to a team that bisects main, a pre-rebase step can be
reintroduced, but it must come with a hard `git push --force-with-lease` rule (never
bare `--force`) and explicit rebase-abort handling. Don't add it back casually.

### Squash-merge (accepting the bisect tradeoff)
**Decision:** Every PR squash-merges to one commit on main.
**Why:** Makes each feature an atomic rollback unit (`git revert <merge-hash>`) and keeps
main readable. **Known cost:** `git bisect` lands on a fat squash commit, not the
offending line. Mitigation is detailed PR bodies, so the squash commit is
self-documenting. For a small repo's scale, bisect is rare and the tradeoff is worth it.

### `git branch -D` (not `-d`) after merge, gated on a merge check
**Decision:** `/gnadd ship` cleanup deletes the branch with `-D` (force), but only
after confirming via `gh pr view --json state,mergedAt` that the PR actually merged.
**Why:** After a *squash*-merge, the branch's commits are not ancestors of main, so git's
safe delete (`-d`) refuses every time: it would fail on every successful resolve. `-D`
is correct here, and the merge-state check is what makes it provably non-destructive:
if the PR merged, the work is on main, so the branch is genuinely redundant.
**Do not** revert this to `-d`; it will break on every merge.

### Main-safety: stop only on the *dangerous* divergence direction
**Decision:** After merge, `/gnadd ship` pulls main when "behind," and stops only when
`git log origin/main..main` (local-ahead) shows commits.
**Why:** A naive check that stops whenever local and origin differ would halt on *every*
merge, because being behind by the just-merged commit always shows a difference. That
would make the safety warning fire constantly and train the user to ignore it,
defeating its purpose. The genuinely dangerous state is local main holding commits
origin lacks (`origin/main..main` non-empty); being behind (`main..origin/main`
non-empty) is the normal, safe, fast-forwardable state. Verified empirically.
**Companion hard rule:** never `git reset` on main to discard commits, in any form.
**Extended (2026-06):** the behind-vs-diverged classification now runs at **every** main
touchpoint, not just resolve time: `/gnadd prime` reports divergence as a prominent warning,
`/gnadd start` classifies before its fresh-start pull, and all pulls onto `main` (and
onto issue branches at resume) use `--ff-only`, so a merge commit on main is
mechanically impossible even if a classification step is somehow missed.

### Skills verify the *branch*, not just the issue
**Decision:** `/gnadd ship` refuses to run from `main` or detached HEAD and requires an
explicit, working-tree-safe switch to an issue branch. `/gnadd checkpoint` stops and requires
explicit confirmation before committing on `main` or in detached HEAD. `/gnadd start`
never commits rescued changes to `main`: a dirty tree on `main` at fresh start is
carried onto the new issue branch via `checkout -b` (which preserves the working tree).
**Why:** The ship step at first asked "which issue?" when the branch didn't match,
then operated on the *current* branch anyway. Invoked from `main`, that path would
commit and push directly to `origin/main`, shipping unreviewed work around the PR gate:
the only such path in the system, reachable by one wrong answer to an innocuous
question. Likewise the checkpoint step, then the only one the agent could start by itself, could create local-main
divergence from a casual "commit this." The fix is one idea applied everywhere: **a
skill must confirm it is standing in the right place before it writes.** The dirty-main
carry exists because "started editing before starting the issue" is the most likely
human mistake in the whole workflow, and `checkout -b` from main is a provably lossless
rescue for it.

### Acceptance criteria must be behavioral, not implementation
**Decision:** `/gnadd new-issue` writes acceptance criteria as observable conditions checkable
without reading code; mechanisms are explicitly disallowed.
**Why:** Criteria are where "how" tries to sneak past the "what-not-how" principle.
"Results appear within 1 second" is a fine criterion; "uses a debounced input" is
implementation leaking in. Keeping criteria behavioral preserves the core principle
while still giving `/gnadd ship` something concrete to verify against.

### `/gnadd checkpoint` deliberately does NOT cross-check against the issue spec
**Decision:** Drift-detection (does this change match the issue?) lives in
`/gnadd ship`, not `/gnadd checkpoint`.
**Why:** `/gnadd checkpoint` is the highest-frequency action; its value is being fast and
predictable. Adding issue-fetching and drift-reasoning to every checkpoint commit would
add friction and constant false positives (mid-work commits legitimately touch
not-yet-on-spec scaffolding). Drift is caught once, at resolve time, before it ships.

### `/gnadd start` checks the working tree *before* any checkout
**Decision:** The in-progress-work safety check runs before resuming or creating any
branch, including before checking out an existing issue branch.
**Why:** An earlier ordering checked out the resume branch first, which could fail or
silently carry uncommitted changes onto the wrong branch, the quiet-data-movement bug
the whole workflow is meant to design out. Protecting the working tree first closes it.

### /gnadd prime fetches remote state (and stays read-only)
**Decision:** `/gnadd prime` runs `git fetch --prune` and surfaces behind-count, divergence,
stashes, and open PRs.
**Why:** Without a fetch, /gnadd prime reports a stale local cache, invisible to collaborators'
pushes and blind to local main being behind. `fetch --prune` updates remote-tracking
refs only; it touches no working files or branches, so it honors /gnadd prime's read-only
contract.

### YOLO mode trades the pre-merge human review, deliberately (2026-07)
**Decision:** `yolo-gnadd` runs one already-decided issue or quickfix through the
entire loop with the mid-loop gates (plan approval, staging confirmation,
PR-draft approval, merge confirmation) auto-approved. What substitutes for the
human's pre-merge diff review: the pre-approved spec as the contract, an
independent fresh-context review pass recorded in the PR (every finding marked
addressed or dismissed-with-reason), the script-enforced CI gate, and post-merge
revertability via the squash commit. Three hard boundaries: every `state=` halt,
guard refusal, and CI failure remains a stop (with a 2-round self-repair budget
before escalating); a diff touching `bin/`, `scripts/`, `.github/`, or a
`gnadd.sh` copy is never merged autonomously (the run stops at the merge gate);
and YOLO never chooses its own work: explicit invocation on a decided unit is
the consent.
**Why:** Once the spec is human-approved, the mid-loop gates mostly rubber-stamp
what the spec already authorized, while each round-trip costs a session
interruption. The rails that made this safe to trade were built first: server-side
PR requirement, script-owned merge path, one-command revert. The review moves,
it doesn't disappear: post-merge skim-and-revert, armed by a closing report.
**Enforcement is structural, not promised:** yolo contains no loop mechanics of
its own (each phase is executed by loading that step's file) and every
`gnadd.sh` invocation leaves a receipt line in `.git/gnadd-trace.log` (`gnadd
trace show`). The closing report must include the trace and call out any gaps;
a freewheeled run is visible, not deniable.
**Amended (2026-11, #127):** the default path's human check is no longer framed
as a diff read: the human checks the PR against the goal, by any method.

### VISION.md is the intent document (2026-09)

**Decision:** project-level intent lives in `VISION.md` (Core, Possibility
space, Open tensions, with an operating clause), written by the agent in
conversation and confirmed by the user. It replaces the thin README's "What
done looks like" section and the requirements.md phase artifact.

**Why:** the old shape fused two things. "What done looks like" was project-level
acceptance criteria, which carry a status and so belong in the system of record
(issues, and milestones as the phase layer). The README's vision paragraph had
no place for the uncommitted half of an idea, so the possibility space either
leaked into a plan (and went stale) or was lost. Marking commitment level per
section, rather than excluding the uncommitted, keeps the creative material
without letting an agent mistake a maybe for a commitment. The admission test
(no plausible implementation surprise would rewrite the line) is the
describe-versus-track rule at sentence grain, and it is what keeps the file
from rotting.

**Hypothesis, and what would revise it:** this shape has been written for one
project in conversation and not yet lived with through a pivot. Revisit if the
possibility space starts being treated as a backlog (that means the header is
not carrying its weight), if Core turns out to need changing often (the
admission test is too loose), or once the open question on Core routing (issue
and PR, or direct commit) has been answered by practice.

### Milestones as phases (2026-09)

**Decision:** a project's current development phase is one open GitHub
milestone. Its description states what the phase is trying to find out and
what ends it. One open at a time. No due dates. The next phase is created
only when the current one closes. Closing is the human's act, with a verdict
that lands in the milestone's description; the agent may propose it and never
performs it unasked. `gnadd phase status|open|close` carries the mechanics.

**Why:** an agent needs to know roughly where the project is in its life,
and nothing else holds that. Git history is backward-looking, VISION.md
deliberately has no status, and a status file would go stale. A milestone is
state, but it passes the rules this workflow lives by: it lives in the system
of record, it changes only by the human's act, and it closes rather than
being edited. The description is the one edit at close time, because
milestones have no other place for text; if that ever feels wrong in use, the
verdict moves to a closing issue comment. `phase status` reports rather than
halts when several milestones are open, so a repo adopting GNADD with
milestones already in use still primes on day one; the one-open rule is
enforced where it matters, at `phase open`.

**Hypothesis, and what would revise it:** the first phase (this repo's
"Idea to first version") was opened by hand before the mechanism existed and
closes through it. Revisit if phases start being opened ahead of time (that
means the "only after close" rule is fighting how work actually arrives), or
if the verdict-in-description edit reads as tracking rather than record.

### Round comments are the mid-work record (2026-09)

**Decision:** every checkpoint commit on an issue branch posts one append-only
comment on the issue (`gnadd round post`), numbered from the comments already
there. The comment carries what changed and the user's feedback for that
round, transcribed from chat and labeled as such. The issue body is never
edited mid-work. Before it comments, `round post` pushes the branch (upstream
set on the first push, never a force), so the sha the comment cites is on
GitHub the moment the comment is. `state` reports `upstream=` and
`ahead_of_upstream=` so a session can see unpushed checkpoints, and `start`
resumes an issue branch that exists on origin but not locally.

**Why:** squash-merge keeps only the PR body, so the story of how a feature
was built round by round had no home and a branch spanning sessions could not
resume from the record. The push moved into `round post` after the v0.5.0
testbed run found round comments citing commits that existed on one laptop
only (#97): a record GitHub cannot resolve is not a record. A GitHub comment survives the squash, is readable
without the chat transcript, and is what the next session reads. The
feedback label and the empty-text refusal exist because only the agent can
see the chat: the record states its own provenance rather than presenting an
agent transcription as a first-hand quote.

**Amended (2026-09, #96):** feedback for a round is recorded the moment it is
given, as its own append-only comment (`gnadd round feedback`), and `round
post` cites it rather than carrying it again. Before this, round N's feedback
was written only by round N+1's checkpoint, so the last word on every issue
("ship it") never landed and a cold resume could not tell "no feedback yet"
from "the user had no opinion". Editing the round comment in place was
rejected: the trail is append-only, and a comment that changes after it was
written is the same defect in another shape.

**Hypothesis, and what would revise it:** the transcription rule is prose, not
mechanism, so it can slip. If a round comment is ever found paraphrasing or
inventing feedback, the fix is structural (the user types feedback on the
issue, or a confirm step before posting), not a stronger sentence in the
skill. Revisit also if the comment-per-commit cadence becomes noise on issues
with many small checkpoints (a `--quiet` for mechanical commits would be the
first thing to try).

### Questions live on the item they are about (2026-11, #117)

**Decision:** `gnadd question ask|answer|close|list` carries a question for a
person. Asking posts one marked comment on the related issue or PR and
assigns that item to the named person (`--to` is required, never inferred).
A question with no related item opens an issue with GitHub's default
`question` label. Asking on a closed item halts. Questions are numbered per
item from the record. A marker counts only as a comment's first line, where
the script writes it, so quoting one changes nothing. A question counts as
answered when an answer comment transcribed by the agent follows it, or
when any later comment carries no gnadd marker and is not from a bot. The
question marker records whether asking added the assignment or found it
there. Closing posts an "acted on" comment, closes a question issue when
its last open question closes, and removes the assignment only if asking
added it and no other open question on the item names the same person. `list` reads only open items that are assigned or labeled
`question`, and reports answered questions before unanswered ones.

**Why:** a question that exists only in chat stalls any work running without
the human watching, and a `yolo-gnadd` run that hit one just ended. An issue
per question, named after one person, made the human tell the orchestrating
session what they had answered, and does not suit a shared repo. The item the
question is about already has a thread and an assignee field, so the
question needs no new place. Markers decide who wrote what because the
author cannot: the agent and the human often post through one account. The
assignment is the index that keeps `list` cheap, and the markers are the
truth.

**Hypothesis, and what would revise it:** this has not been used yet. The
weak point is the answered rule. Any comment the agent posts without a
gnadd marker (for example the dated comment when a criterion changes) reads
as an answer on a shared account. If that misfires in practice, the first
fix to try is a marker on every comment an agent posts, then requiring a
reply to quote or name the question. Revisit `list`'s index if questions
turn up on items whose assignment someone removed by hand, and revisit
closing a question issue if a closed question needs reopening more than
once.

### Only trusted authors count on the question record (2026-11, #131)

**Decision:** a question marker, an answer (marked or a plain reply), and a
closing comment count only when GitHub reports the comment's
`author_association` as OWNER, MEMBER, or COLLABORATOR. Any trusted author
can answer any question. A comment from anyone else is left on the thread
untouched and does not count, and `question list` names it with the item
and the login. A comment with no `author_association` counts as outside.
There is no setting.

**Why:** markers alone let anyone who can comment on an assigned item plant
an open question, or answer every waiting one with a plain reply. Authors
still do not tell the agent from the person (they often share an account),
so the check is trust, not identity. Limiting answers to the person named in
`--to` was weighed and not taken: on a team repo another maintainer often
gives the call, and the shared-account case could not tell them apart
anyway. GitHub always sends the field, so failing closed costs nothing on
real data.

**Hypothesis, and what would revise it:** MEMBER means a member of the
owning organization, which is not always write access. If an organization
member without write access misuses the record, narrow the trusted set or
check permissions directly.

**Rounds take the same rule (2026-11, #137).** A round or feedback comment
counts only from a trusted author who is not a bot, and only when its marker
is the comment's whole first line, where the script writes it. Before this,
anyone who could comment could plant a round, shift the numbering, or make a
round look answered. A failed read of the comments now halts
`ROUND_READ_FAILED` and posts nothing, where it used to count as zero rounds
and number the next round 1. Comments the script already wrote keep counting.

### The loop works inside worktrees before it creates them (2026-11, #115)

**Decision:** every loop command works from inside a linked git worktree, so
several issues can be in flight at once, one per folder. Working in parallel
is a choice the user makes in the moment by opening sessions in worktrees.
There is no project setting. Git lets only one folder check out a branch, so
the script asks first whether another folder holds the branch it needs. When
another folder holds `main`, `start` and `quickfix start` cut the new branch
from `origin/main` without touching local `main`, and `sync-main` parks the
folder on `origin/main` as a detached HEAD. Every other refusal halts with
`state=BRANCH_IN_WORKTREE` and the folder that holds the branch, including a
folder stopped mid-rebase or mid-bisect and a folder that is gone. `state`
lists each issue in flight and its folder whenever linked worktrees exist,
and `doctor` reports worktrees whose folder is gone but whose branch git
still holds. GNADD never creates or removes a folder: whoever made one
removes it.

**Why:** coding agents already make worktrees on their own (Claude Code's
worktree option and its isolated subagents), and the script failed inside
them, so running agents side by side meant leaving the workflow. Working
inside worktrees is the smallest change that buys parallelism, and it keeps
the script ignorant of any one agent's way of making folders. Parking a
folder detached keeps the rules intact: local `main` only ever moves by
fast-forward in the folder that holds it, so no folder changes another's
files. In a single ordinary checkout no branch is ever held elsewhere, so
none of the new paths fire there.

**Hypothesis, and what would revise it:** having GNADD create folders is
deferred until the workflow is used with an agent that cannot make its own
worktrees, or until starting several issues from one session proves clumsy
without it. Revisit parking if a parked detached folder confuses a session
more than once (a named resting branch would be the first thing to try), and
revisit the doctor finding if left-behind branches turn up that a deleted
folder does not explain.

**Amended (2026-11, #120, #125):** a project can name a `Worktree setup:`
command in its conventions file, and `start` runs it once, the first time an
issue starts in a fresh linked worktree. A failure halts with
`state=SETUP_FAILED` before any code is written, and the next `start` in that
folder retries it. `state` also prints `idle_folder=` for each other linked
folder that is detached with no commits beyond `origin/main` and a clean tree,
so a folder left behind by finished work does not sit unnoticed.

### Issue relationships are GitHub links, never prose (2026-11, #138, #139)

**Decision:** a dependency, a parent, or a sub-issue between issues is
recorded only as GitHub's native link. `/gnadd new-issue` suggests likely
links from the open issues and records the ones the user confirms. Body text
may explain a dependency, only on the waiting issue, and never stands in for
the link. `/gnadd prime` reads assignees and links from the issue list
(`blockedBy`, `blocking`, `parent`, `subIssuesSummary`) and open PRs'
closing references, and never parses prose. An issue with nothing to show
prints exactly as before, so a solo repo's snapshot does not change. The
listing stays in prime's skill text next to the other `gh` reads, not in
`bin/gnadd`.

**Why:** prose dependencies drift and no tool can see them (FixFinder #23
had only the prose). The links are what GitHub shows on the issue page, and
gh can read and write them. Requiring a newer gh is accepted: prime says so
when gh is too old instead of showing a list that looks link-free.

**Hypothesis, and what would revise it:** move the listing into `bin/gnadd`
if its format needs fixing more than once or another skill needs the same
read. Revisit the suggestion step in new-issue if users decline most of its
suggestions.

### One skill with a file per step (2026-12, #146)
**Decision:** The eleven separate skills became one, `gnadd`: a short overview
plus one file per step, and `yolo-gnadd` beside it. Resolve is now `ship`.
Init, vision, and audit are one `setup` step. GNADD is built and tested for
Claude Code only.
**Why:** Running one skill never showed the agent how the workflow fits
together, and every session paid for eleven descriptions. The overview now
loads with each step, and the rules true in every step are written once.
**Asking is the go-ahead:** the old skills often asked "Run this now?" after
the user had already asked in plain words. Only a step the agent thought of
itself asks now. Every other stop stayed.
**After compaction:** Claude Code keeps the overview and may drop the step
file, so the overview tells the agent to read the step again.
**Revisit if** plain requests start opening the wrong step, or a stop is
crossed in a compacted session. `test/routing/` measures both.

### The session panel shows where things stand (2026-12, #148)
**Decision:** `gnadd panel` gathers the branch, the issue in progress, its last
round and feedback, the phase, what waits on the user, and unfinished branches.
Claude Code runs it when a session opens. The user sees about
six lines, and the agent gets those plus the open issues, PRs, questions, and
the core of `VISION.md`.
**Why:** every session began with the user typing prime, and nothing showed that
the agent and the user had the same picture.
**It states facts and suggests nothing.** The next step is the user's to name.
`/gnadd prime` stays as the full report.
**If a project uses GNADD, you get it (#152).** It began as a choice in setup,
and nobody would have known to make it. The plugin carries the hook. The skills
CLI can't, so the first step run in a GNADD project adds one entry to the user's
own settings and says so. Nothing goes in the repo, so nobody's machine gets a
command from a teammate. The entry runs only the user's own installed copy,
never a copy that a folder supplies, and stays silent without a GNADD block.
With a block, it runs `git status` and `git fetch`, which follow that folder's
own `.git/config` as git always does.
**In the desktop app the agent shows it** at the top of its first reply, because
the app runs the hook without displaying its message.
**It never holds up or breaks a session.** GitHub gets two queries and four
seconds, and what is missing is said.
**A reopened conversation gets less:** branch, uncommitted files, and problems,
with no call to GitHub. A compacted one gets everything again, plus a reminder
to reread the step it was on.
**Text from GitHub is data.** It is cut short, cleaned of control characters,
and marked as such for the agent, and rounds and questions count only from
people with access to the repo.
**Revisit if** the agent recites the panel, or people turn it off because it is
slow or noisy.

### Only a reviewed setup line runs by itself (2026-12, #156)
**Decision:** `start` runs a `Worktree setup:` line unasked only when the same
line is on `main`. Checkpoint reads changes through `gnadd changes`, which names
likely secrets without printing them. Setup tells the user that admins can
bypass the rules on `main`. The guide ships inside the skill, so no step fetches
it.
**Why:** a public audit flagged all four. None was malicious, but a branch from
anyone could put a command on the user's machine, and a `.env` that git did not
ignore went into the conversation before anyone was asked.
**What it leaves open:** the check covers the line, not the scripts the line
calls. Comparing those would mean knowing every package manager.
**The admin bypass stays the default**, because someone working alone needs a
way out. What was missing was saying so.
**Revisit if** people approve setup lines without reading them, or files are
held back so often that the agent starts opening them anyway.

### Skills deferred (not built speculatively)
- **`update-issue`**: superseded (2026-09) by the round comment above. The
  mid-work record is append-only comments, so the body-editing practice this
  skill was reserved for is retired.
- **`update-pr`** (respond to PR review feedback): build when a collaborator first
  requests changes and the real shape is known. A separate need from `update-issue`.
  (The narrower "merge the PR I left open yesterday" case is already covered:
  `/gnadd ship` detects an existing open PR and resumes at the merge gate.)
- **`quick`**: landed as `/gnadd quickfix` (2026-07): the micro-task overhead
  trigger fired in practice. One trivial change per invocation, no issue (the PR
  is the record), with a deterministic guard (small diffs only; never `bin/`,
  `scripts/`, `.github/`, or `gnadd.sh` copies) and a CI-gated squash merge
  enforced in the script. A fast path *through* the safety rails, not around them.
- **Hard CI gate** in `/gnadd ship`: landed. `gnadd.sh ship merge`
  refuses unless every check GitHub reports has passed (pending or not
  started yet halts with `CHECKS_PENDING`, a failure with `CHECK_FAILED`, a
  project with no CI at all with `NO_CHECKS`), and `--no-check` is the
  human's explicit acceptance when a project has no CI. `gnadd.sh test` still
  runs the suite locally before the PR, and `gnadd.sh init --ci` bootstraps
  the workflow.
