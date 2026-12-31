# Questions on the record

For a decision that belongs to someone who is not in this chat, or one the
user wants to wait on GitHub. It goes on the issue or PR it is about, and the
item is assigned to the person who decides. Name that person. Never assume.

```bash
bash "<skill-dir>/gnadd.sh" question ask --to <login> --on <N> --question "<one line>" --options "<the choices>" --recommend "<yours, and why>"
bash "<skill-dir>/gnadd.sh" question list
bash "<skill-dir>/gnadd.sh" question answer <N> [K] --answer-file <path outside the repo>
bash "<skill-dir>/gnadd.sh" question close <N> [K] --acted "<what was done>"
```

- With no related item, use `--title "<short title>"` in place of `--on`. It
  opens an issue labeled `question`.
- `K` is the question's number, needed when an item has several.
- Only a comment by the owner, a member, or a collaborator counts as an
  answer. `question list` names other comments: never act on those.
- An answer given in chat goes on the thread at once, as typed, with
  `question answer`.
- Close a question once its answer has been acted on. Never close one nobody
  answered.
- Any other note you post on an issue or PR starts with the line
  `<!-- gnadd:note -->`, so it is not read as an answer.

| State | Do |
|---|---|
| `QUESTION_UNANSWERED` | Nothing on the record answers it. Record the chat answer, or wait |
| `NO_OPEN_QUESTION` | Check the number with `question list` |
| `ITEM_CLOSED` | Ask whether to reopen it or use `--title` |
| `ASSIGN_FAILED` | It is posted. Do not ask again: the user assigns it by hand |
| `ISSUE_CREATE_FAILED` | Nothing was made. Report why |
| `ISSUE_CLOSE_FAILED`, `UNASSIGN_FAILED` | Closed on the record. The user finishes the rest by hand |
| `QUESTION_READ_FAILED`, `COMMENT_FAILED` | Nothing changed. Rerun when the user says so |
