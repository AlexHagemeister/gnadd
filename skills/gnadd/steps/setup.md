# Setup

Get a project onto GNADD and keep it there. Three jobs, usually once each:

- **Turn on the workflow** in a repo, or refresh it: this page.
- **Write or revise `VISION.md`:** read [setup-vision.md](setup-vision.md)
  and follow that instead.
- **Check how well a repo follows the workflow:** read
  [setup-audit.md](setup-audit.md) and follow that instead.

To turn the session panel on or off, do only step 5.

If the user names none, run `gnadd.sh state`. `conventions=old_names` means
the repo's GNADD block is from an older version: refresh it with this page.
Otherwise ask which, and say that this page changes the repo's GitHub settings
while the check changes nothing. For a repo with history and no GNADD block in
`CLAUDE.md` or `AGENTS.md`, suggest the check first.

What this page sets up: GitHub enforces the rules itself (squash-only merges,
a PR required on `main`, no force pushes), and a short block in the
conventions file tells every agent the repo runs GNADD and how to preview it.
A rerun changes only what differs. Any `state=` not explained here: read
[halts.md](halts.md) and settle it with the user.

## 1. Confirm the repo is on GitHub

```bash
gh repo view --json nameWithOwner --jq .nameWithOwner
```

If this fails, stop and say so. Point to `gh repo create` and
`git remote add origin`. Creating the repo is the user's step.

Run everything here on `main`, in the folder that holds `main`.

## 2. Turn on the rails

Say first that this sets squash-only merges and the rules on `main`, and puts
them back if someone has loosened them since.

```bash
bash "<skill-dir>/gnadd.sh" init
```

Add `--ci` if the user wants a small GitHub Actions test workflow, and
`--strict` if they want no admin bypass. Say which rails changed and which
already held.

**Tell them about the bypass.** `admin_bypass=yes`: the rules stop everyone
except repo admins, and that includes you when you use an admin's login. It is
there so someone working alone can get out of a jam. Say so in one or two
plain lines, and that emptying the bypass list in the repo's Settings > Rules >
gnadd-main ends it. `ruleset=exists`: the rules were left as they are, so point
to that same list.

- `merge_policy=failed`: relay the script's note about repo Settings.
- `ruleset=failed`: `main` is not protected. If `ruleset_error=` says to
  upgrade or make the repo public, the user chooses: make it public, upgrade,
  or go on without the server guard. Otherwise show the line and relay the
  note.
- `GH_UNAUTHENTICATED` or `NO_REPO`: stop and settle it with the user.

## 3. Ask how to preview and prepare it

Look for an obvious preview command before asking:

```bash
test -f package.json && grep -E '"(dev|start|preview)"' package.json
test -f Makefile && grep -E '^(dev|run|serve|preview):' Makefile
ls .claude/launch.json 2>/dev/null
test -f README.md && grep -nE 'localhost:[0-9]+|(npm|pnpm|yarn|bun) (run )?(dev|start|serve|preview)|make (run|dev|serve)|http\.server|runserver|cargo run|go run' README.md
```

- **Preview:** propose what you found and ask the user to confirm it, or ask
  "How do you start a preview of this? A command, or a URL." "None yet" is
  fine. Never guess silently: later sessions run this line.
- **Fresh worktrees:** ask what one command makes a new worktree runnable, with
  a proposal if there is an obvious one. "None" is fine. Anything longer than
  one simple command belongs in a project script.

## 4. Write the block

```bash
bash "<skill-dir>/gnadd.sh" conventions --preview "<confirmed>" --setup "<confirmed, or none>"
```

Leave out `--preview` if there is none. The script picks `CLAUDE.md` or
`AGENTS.md` and touches only its own block. `--file` chooses the other one.
`CONV_FILE_CONFLICT` means the block is already in the other file: tell the
user, and rerun without `--file` or let them move it. `CONV_REFRESH_FAILED`
means the update failed: relay the message, which says where the text is, and
stop.

A block from an older GNADD gets the current command names. Each `old_name=`
line is the project's own text that still names a retired skill. Show the user
all of them with the wording you suggest, and change only what they approve. A
fix in the conventions file lands with this PR. Other files go through
`/gnadd quickfix` afterwards.

## 5. Say that the session panel is on

`panel=turned_on` from step 4 means sessions in every GNADD project on this
machine now open with a short panel showing where things stand. Tell the user
in one line, and that "turn off the panel" undoes it. Do not ask about it. With
the plugin there is no such line, because the panel is already on. Say that
instead.

`panel=not_turned_on`: give the reason in one line and carry on.

To turn it on or off when the user asks:

```bash
bash "<skill-dir>/gnadd.sh" panel off              # this project
bash "<skill-dir>/gnadd.sh" panel off --everywhere # this whole machine
bash "<skill-dir>/gnadd.sh" panel on               # this project again
bash "<skill-dir>/gnadd.sh" panel on --everywhere  # undoes the machine-wide off
```

If they don't say which, "off" means this project. Say so. These can stop, with
the settings file as it was:

- `PANEL_NEEDS_JQ`: the edit needs `jq`. The user can install it and rerun.
- `PANEL_SETTINGS_UNREADABLE`: the user's Claude Code settings file is not
  plain JSON, could not be written, or was being changed. Show the message. The
  user fixes it, or you rerun.
- `PANEL_GITCONFIG_FAILED`: the machine-wide off is kept in the user's global
  git config, and it could not be written. Show the message.

## 6. Land the files

```bash
bash "<skill-dir>/gnadd.sh" init land
```

This commits only setup's own files on a branch, pushes, and opens a PR. Then:

```bash
gh pr checks <PR> --watch
bash "<skill-dir>/gnadd.sh" ship merge <PR>
bash "<skill-dir>/gnadd.sh" sync-main
bash "<skill-dir>/gnadd.sh" cleanup <PR> quickfix/gnadd-init
```

- `landed=none`: already on `main`. Skip to the report.
- `NO_CHECKS`: say nothing automated checked it. Rerun with `--no-check` only
  with the user's go-ahead.
- `CHECK_FAILED`: stop. The user decides.
- `INIT_LAND_FOREIGN_FILES`: other changes are in the tree. Ask how to handle
  them, then rerun.
- `NOT_ON_MAIN`: stop. The files were written in this folder: say where they
  are. Rerunning steps 2, 4, 5, and 6 from the folder that holds `main` is safe,
  and the copies left here are the user's to remove.
- `PUSH_FAILED`: the commit is on `quickfix/gnadd-init`. Once access is fixed,
  run `ship push`, create the PR, and carry on from `ship merge`.

## 7. Report

Two lists. **Done:** each rail, the block and its preview line, the panel,
and the PR.
**Still yours:** anything uncommitted, CI if not added, and `VISION.md` or the
first issue. Offer those two. Do not start either unasked.
