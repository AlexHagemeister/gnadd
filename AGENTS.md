## Learned User Preferences

- Prefer copy-based `npx skills` install (`--copy`) over symlinks for published skills — reliability over live sync.
- Keep consumer install docs minimal and set-and-forget; link to the [skills CLI](https://github.com/vercel-labs/skills) for agent names, flags, and scope details.
- Use `gh` for GitHub operations rather than the web portal.
- Superseded (2026-07, "Server-side rails" decision in GNADD.md Part 5): direct commits to `main` for small doc-only changes. All changes route through the loop; trivial ones through `/gnadd quickfix` (the formerly deferred `quick` skill, now shipped).
- GNADD is built and tested for Claude Code only (Alex, 2026-12, #146). `scripts/sync.sh` installs there by default.
- Solo GNADD usage. One active issue per folder; several at once is the user's choice in the moment, made by opening sessions in linked worktrees (no project setting).
- Ask for critical-path confidence before large implementations; proceed when the user says go/proceed.
- CodeRabbit check failures from rate limiting ("Review rate limited") are not merge blockers; the CI `test` check is the gate that matters.

## Learned Workspace Facts

- GitHub remote: `AlexHagemeister/gnadd`.
- The `gnadd` skill is a hub, `skills/gnadd/SKILL.md`, plus one file per step under `skills/gnadd/steps/`. `skills/yolo-gnadd/SKILL.md` is a separate skill because only a separate skill can be closed to the agent (`disable-model-invocation`). It loads the step files by path.
- GNADD workflow: GitHub Issues, branches, PRs, and git history are the sole system of record.
- `GNADD.md` is the canonical workflow guide; `README.md` covers install; skills are the executable spec.
- Git mechanics are canonical in `bin/gnadd`; `scripts/build.sh` copies it into the `gnadd` skill as `gnadd.sh` (never edit the copy); `test/run.sh` is the zero-dependency test suite (gh stubbed at `test/stub/gh`) and fails if the copy drifts.
- Run one case with `bash test/run.sh <name>` (the name after `if t` in the file), or a set with a glob in quotes (`bash test/run.sh 'question_*'`). A filter that matches nothing exits nonzero. The full run (no argument) also runs `scripts/lint.sh`, the same lint CI runs. Without shellcheck it prints `lint SKIPPED`, which is not a pass.
- Author local sync: `./scripts/sync.sh` (runs build.sh first); post-push refresh: `npx skills update` with the same scope (`-g` or project) used at install.
- Releases: `./scripts/release.sh vX.Y.Z` stamps the version and repins the canonical-guide URLs in the help, setup-audit and setup-vision files to the tag.
- `.gitignore` excludes `.cursor/`.
- When `GNADD.md` and a skill disagree on mechanics, the skill wins; when a skill and `bin/gnadd` disagree, the script wins.

- Testing the skills end to end after a change: `test/TESTBED.md` is the procedure (throwaway repo, phased subagents, findings become issues here).

<!-- gnadd:conventions -->
## GNADD

This repo runs GNADD (Git-Native Agent-Driven Development): GitHub issues,
branches, PRs, and git history are the sole system of record. No task files,
no progress notes. Every change lands through an issue, a branch, and a PR, or
through `/gnadd quickfix` for a trivial one.

Use the `gnadd` skill for issues, branches, commits, and PRs, even for a bare
"commit this". Do not do them with plain git or gh. Run `/gnadd prime` before
picking up or planning work, not to answer a question. Project intent lives in
`VISION.md` when present.

Preview launch: (none yet: put the command or URL that starts a dev preview here)
<!-- /gnadd:conventions -->
