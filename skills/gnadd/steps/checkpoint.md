# Checkpoint

Commit the current work as one save point and, on an issue branch, record the
round on the issue. Whether the issue is finished is not decided here.

## 1. Check the branch

```bash
bash "<skill-dir>/gnadd.sh" guard-commit
```

- `state=ON_MAIN`: stop. Commits on local `main` are what the rest of the
  workflow treats as damage. Offer `/gnadd start`, which carries uncommitted
  work onto an issue branch. Commit to `main` only if the user explicitly
  confirms it after hearing that.
- `state=DETACHED_HEAD`: stop. A commit here belongs to no branch and is easy
  to lose. Offer `git switch -c <name>`. Go on only if the user explicitly
  confirms.
- Otherwise note `issue=<N>`.

## 2. Agree what goes in

Look at the changes only with this command. Never run `git diff` yourself here:
it prints secrets into the conversation, and they stay there.

```bash
bash "<skill-dir>/gnadd.sh" changes
```

This shows every change, new files included. `changes=none`: say so and stop.

`held_back=` names a file that looks like it holds a secret. Its contents are
kept out of this conversation on purpose, so do not open it or diff it
yourself. Name it to the user and ask. Read it only if they say it holds no
secret. `not_shown=` names a change with nothing to print, such as a link to a
folder or a repo inside this one. Mention it.

Show the file list with what you would include. Ask before including anything
doubtful: a held back file, logs, scratch or generated files, a
lockfile change on its own, files in odd places. Stage only what the user
confirms. "All" means all of it, but name any held back file first.

## 3. Commit

```bash
git add <confirmed files>
git commit -m "<type>: <summary>" -m "<body, if needed>" -m "Re #<N>"
git log -1 --format="%h %s"
```

Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `style`, `perf`,
chosen from what changed. On an issue branch always include `Re #<N>`. Never
`Closes` or `Fixes` here: those belong to the PR.

## 4. Record the round (issue branch only)

```bash
bash "<skill-dir>/gnadd.sh" round post --changed "<what this checkpoint changed, one or two lines>" --feedback-file <path outside the repo>
```

It pushes the branch, never forcing, then posts a numbered comment on the
issue. The feedback is what the user said about the round before:

- **Their words as typed**, typos included. Never tidy or summarize.
  `--feedback "<text>"` does for a short line.
- **They said nothing:** pass `--no-feedback "<reason>"`. Never fill it in.
- **Already recorded** with `round feedback`: pass no feedback flag.

`PUSH_FAILED`, `COMMENT_FAILED`, and `ROUND_READ_FAILED` all leave the commit
safe. Report it, never force, and rerun when the user says so.

Report the hash. If work remains, carry on with it. Mention `/gnadd ship` only
as something for when the user feels done.
