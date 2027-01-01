# Security Policy

## Supported versions

Only the latest release (and current `main`) is supported. There are no
backported fixes.

## Reporting a vulnerability

Please report vulnerabilities **privately** via GitHub's vulnerability
reporting: **Security → Report a vulnerability** on this repository. Do not
open a public issue for security problems.

## What counts as a vulnerability here

These skills instruct coding agents and execute shell commands (`git`, `gh`,
and a project's own worktree setup command) with the full permissions of
your agent. Reports are especially welcome for:

- Ways `gnadd.sh` could be induced to perform destructive or
  history-rewriting git operations despite its guards
- Prompt-injection vectors in the skill documents themselves
- Anything that could cause an agent following these skills to push
  unreviewed work to a protected branch

## A note for installers

Review skills before installing them — installed skills run with your
agent's full permissions. All git mechanics here are concentrated in one
auditable script ([`bin/gnadd`](bin/gnadd), copied verbatim into the
`gnadd` skill), and its behavior is covered by the test suite.

The script runs two kinds of command that GNADD does not write:

- **The project's worktree setup command.** When `gnadd start` runs in a linked
  worktree that has not been set up yet, it runs the `Worktree setup:` line of
  the conventions file (`CLAUDE.md` or `AGENTS.md`). It runs without asking
  only when the same line is on `main`. Otherwise it stops with
  `SETUP_NEEDS_APPROVAL`, runs nothing, and prints the command for you to
  approve. This checks the line, not what the line calls: `npm install` or
  `./setup.sh` can do something new on a branch while the line stays the same.
  Read those on a branch from someone you do not know.
- **The project's tests.** `gnadd test` runs the command the project defines,
  such as `npm test`, from the branch you are on.

By default, the rules that `gnadd init` puts on `main` let repo admins bypass
them, and an agent using an admin's login is an admin. `--strict` leaves the
bypass out, and setup tells you where to remove it later.

The session panel adds one entry to your own Claude Code settings the first
time a GNADD step runs in a GNADD project, and says so. When a session opens,
the entry runs only the copy of the script installed for your user, never one
that a folder supplies. In a folder with no GNADD block it does nothing. With
one, it runs `git status` and `git fetch`, which follow that folder's own
`.git/config`, and it gives the agent issue and PR titles and round comments,
marked as data. "Turn off the panel everywhere" removes the entry.

`gnadd changes`, which checkpoint uses, names files that look like they hold
secrets without printing them. It goes by file name and well-known key formats,
so a password in an ordinary file can still be shown. Keep secrets in files
that git ignores.

Questions on the record (`gnadd question`) count a question or an answer
only from the repo's owner, members, and collaborators. A comment from any
other account stays on the thread but is not counted, and `question list`
names it, so a stranger's comment cannot pose or answer a question an agent
will act on.
