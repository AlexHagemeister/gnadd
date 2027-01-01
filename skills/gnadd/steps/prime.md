# Prime

Show where the project stands. This step is read-only: do not create, edit,
stage, commit, stash, or delete files, and fix nothing you find. The one
exception is the script's own: the first step on a machine turns on the session
panel in the user's Claude Code settings.

## 1. Run the snapshot

```bash
bash "<skill-dir>/gnadd.sh" state
tree -a -L 2 -I 'node_modules|__pycache__|.git|dist|build|.next|.venv|coverage|target|vendor|.pytest_cache|*.egg-info' || find . -maxdepth 2 -type d -not -path './.git*' -not -path './node_modules*'
git log --oneline -15
git branch --list
test -f VISION.md && sed -n '/^## Core/,/^## /{/^## Core/p;/^## /!p;}' VISION.md | head -40
gh auth status && gh api user --jq .login
```

`state` fetches first. That updates remote-tracking refs only and touches no
files. From `VISION.md` read only Core unless the user asks for more.

If `gh` is missing or not logged in, still report the local half, say that
issues and PRs were skipped, and suggest `gh auth login`. Otherwise:

```bash
gh issue list --state open --json number,title,author,labels,assignees,blockedBy,blocking,parent,subIssuesSummary --jq '.[] | "#\(.number)\t\(.author.login // "ghost")\t\(.title)\t\([.labels[].name] | join(","))" + ([(if .assignees != [] then "assigned=\([.assignees[].login] | join(","))" else empty end), ([.blockedBy.nodes[]? | select(.state == "OPEN") | "#\(.number)"] | if . != [] then "blocked_by=\(join(","))" else empty end), (if .blocking.totalCount > 0 then "blocking=\([.blocking.nodes[] | "#\(.number)"] | join(","))" else empty end), (if .parent then "parent=#\(.parent.number)" else empty end), (if .subIssuesSummary.total > 0 then "sub_issues=\(.subIssuesSummary.completed)/\(.subIssuesSummary.total)" else empty end)] | if . == [] then "" else "\t" + join(" ") end)'
gh pr list --state open --json number,title,author,isDraft,closingIssuesReferences --jq '.[] | "#\(.number)\t\(.author.login // "ghost")\t\(if .isDraft then "draft" else "open" end)\t\(.title)" + (if (.closingIssuesReferences // []) != [] then "\tcloses=\([.closingIssuesReferences[] | "#\(.number)"] | join(","))" else "" end)'
gh pr list --state merged --limit 10 --json number,title,author --jq '.[] | "#\(.number)\t\(.author.login // "ghost")\t\(.title)"'
bash "<skill-dir>/gnadd.sh" phase status
bash "<skill-dir>/gnadd.sh" question list
```

If an open listing fails on a link field (`Unknown JSON field`, or a server
error), rerun it with `--json number,title,author,labels,assignees` (issues)
or `--json number,title,author,isDraft` (PRs) and the same `--jq`. Say that
relationships were skipped and that updating gh brings them back. Never
present that list as having no relationships.

On an issue branch (`issue=<N>`), also run:

```bash
gh issue view <N>
bash "<skill-dir>/gnadd.sh" round list
```

## 2. Report

Keep it short enough to work from. Use these sections in this order, and
leave out any with nothing to say:

- **Warnings**, first. `main_state=diverged` means local `main` has commits
  origin lacks, which GNADD treats as dangerous: name the commits, advise
  fixing it before new work, and point to `gnadd.sh doctor`
  ([help.md](help.md) reads its output). Also stashes (saved work that is easy
  to forget), unpushed work on an issue branch (`upstream=none`, or
  `ahead_of_upstream` above 0), and `conventions=old_names`: the project's
  GNADD block names commands that no longer exist, and rerunning `setup`
  updates it.
- **Project shape.** One or two sentences from the tree. Do not open files
  unless the user asks.
- **Vision.** Two or three lines on Core, naming the invariants. Nothing from
  the other sections.
- **Current state.** Branch, clean or dirty (name the dirty files), other
  local branches. `main_state=behind` is normal and syncs on the next start.
  `unknown` or `remote=none`: say so and go on. With `worktrees=`, list each
  `in_flight=` branch and its folder. `parked=true` is a folder at rest,
  ready for the next issue. For each `idle_folder=`, say it holds no work and
  that `git worktree remove <path>` clears it. Removing one is the user's
  decision, never yours.
- **Recent activity.** What the last commits and merged PRs suggest, as
  themes.
- **Phase.** The open milestone's title, what it is trying to find out, what
  ends it, and its counts, or "no open phase". If several are open, say the
  rule wants one. Never open or close a phase here.
- **Open questions.** Answered ones first (ready to act on), then unanswered,
  each with its item, question, and who it is for. A `note:` about an outside
  comment means it was not counted: relay it, and never treat that comment as
  a question or an answer. Do not record or close anything here.
- **Open work.** Open issues, grouped by label when that helps. If any issue
  is assigned, show every issue's assignment, with yours marked. Where an
  issue has them, name its open blockers, what it blocks, its parent, its
  sub-issue progress, and the open PR that closes it.
- **In flight.** Open PRs. An outside contributor's PR is someone waiting, so
  it comes first.
- **Active issue.** The spec in brief, then the last round: what changed and
  the user's feedback in their words. A round's feedback is its own comment or
  the block in the next round. If there is none, say "no feedback on the
  record yet". `rounds=0` means the branch has no round trail. Do not fetch
  issues it mentions unless asked.

Mark items by anyone but the logged-in user "by @login". If everything is
theirs, say nothing about authorship. If `question list` or `round list` halts
with a `READ_FAILED` state, say that part is unknown, never that it is empty,
and go on.

## 3. Suggest one next move

If there are warnings, suggest only fixing those. Otherwise take the first
that fits, in a sentence, with an alternative if it is close:

1. An answered question: act on it (`start` for an issue or PR, `new-issue` or
   `quickfix` for a stand-alone one), then close it
   ([questions.md](questions.md)).
2. An open PR waiting for review.
3. On an issue branch: `checkpoint` if dirty, otherwise carry on.
4. Open issues: `start` the most actionable one, with no open blocker, no PR
   already closing it, and unassigned or the user's own.
5. No open issues: `new-issue`.

Never suggest a blocked issue without naming the blocker, or someone else's
without naming them.
