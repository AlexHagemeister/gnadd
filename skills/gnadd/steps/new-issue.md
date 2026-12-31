# New issue

Turn what the user wants into a GitHub issue that says what and why, never
how. Nothing is created until the user approves the draft.

## 1. Find out what is missing

Take everything you can from the conversation and the repo first. Do not ask
the user to repeat what was just discussed, or to answer what you can look up.
Then interview for what is left:

- **One question at a time**, each with your recommended answer. Wait for the
  reply before the next.
- Settle these before drafting: what is wrong or missing and for whom, what
  done looks like, the conditions that prove it, what is out of scope, and any
  hard limits.
- Ask about behavior. Turn talk of implementation into the outcome it serves.
- Stop when you can write the criteria without guessing. A one-line fix may
  need no questions. A cold start may need many.

If `VISION.md` exists, read its Core. If the issue would fight an invariant,
say so before drafting. Offer to cite the invariant it serves: one question,
the user's call.

**One slice per issue.** An issue is one thin behavior that can be built and
checked on its own. If it holds several (criteria that cluster into separate
areas, "and also" additions, a title that needs an "and"), stop and say so,
list the slices you see, and ask which one this issue covers. The user may
choose to keep them together.

**Links.** Once scope is settled, read the open issues
(`gh issue list --state open --json number,title,body`). Suggest only strong
candidates for "blocked by", "blocking", or "parent", one question each with a
reason. Record only what the user confirms. A link lives only as a GitHub
link: never write "depends on" in the body without one.

## 2. Draft and get approval

Show the whole draft:

```markdown
Title: <specific summary, such as "Navbar shows stale user data after a profile update">
Label: <bug | enhancement | documentation | chore>
Links: <only if confirmed>

## Problem / Motivation
<what is wrong or missing, as someone would observe it>

## Desired Outcome
<how things behave when it is done>

## Acceptance Criteria
- [ ] <something a person can check by using it, without reading code>

## Constraints / Non-goals
<only real boundaries, and what is out of scope>

## Context
<only what a later session would need: links, paths, the invariant it serves>
```

- Two to five criteria for most issues. "Submitting a bad email shows an error
  and saves nothing" is one. "Calls the /search endpoint" is not: a criterion
  that has to name a function, file, or library belongs in the build
  conversation. A measurable limit is fine, the way to reach it is not.
- Leave out empty sections. Only a one-line fix may go without criteria. Add
  `## Subtasks` only for real behavioral parts.
- If it still looks like several issues, say so again before asking.

Take edits to any part. Then ask whether to create it. Do not create it until
the user approves the draft and says to create it. One reply can do both.

## 3. Create it

1. If the label is not on the repo (`gh label list --search "<label>"`),
   create it with `gh label create`.
2. Check for a phase, once per session, and if one is open offer to attach the
   issue to it (attaching is the default):

   ```bash
   bash "<skill-dir>/gnadd.sh" phase status
   ```

3. ```bash
   gh issue create --title "<title>" --body "<body>" --label "<label>" [--milestone "<phase title>"] [--blocked-by <N,...>] [--blocking <N,...>] [--parent <N>]
   ```

   If this fails, never just rerun it. gh creates the issue before it adds
   links, so it may already exist. Look with
   `gh issue list --state open --search "<title> in:title"`. If it is there,
   add what is missing with `gh issue edit <N>` (`--add-blocked-by`,
   `--add-blocking`, `--parent`). If it is not and gh does not know a link
   flag, ask the user to update gh or to accept the issue without links.
4. If there were links, read them back with
   `gh issue view <N> --json blockedBy,blocking,parent` and fix any missing.

Report the number, the URL, and the links. Suggest `/gnadd start <N>`, or going
back to what the user was doing.
