# Vision

Write `VISION.md` with the user by talking it through. They talk, you sort and
read it back, they confirm, you write. The words in the file are theirs.

The file has three parts: **Core** (true no matter what gets built),
**Possibility space** (everything else, none of it a commitment), and **Open
tensions** (what is unresolved). Read the full shape in `GNADD.md`, section
"The intent document: VISION.md", from the repo root inside the GNADD repo or
from this pinned URL (moved only by `scripts/release.sh`):

https://raw.githubusercontent.com/AlexHagemeister/gnadd/v0.7.0/GNADD.md

## 1. Look for an existing file

If `VISION.md` exists, read all of it, say in two or three lines what it
holds, and ask what the user wants to change or add. Work only on that. Do not
start over or question what they did not raise.

## 2. Take the brain dump

Ask for the idea as they would tell a friend, in one go. Then listen: no
questions, no request for structure. If you get only a sentence or two, ask
once for more. A thin file that is all theirs beats a full one you padded.

## 3. Interview for Core

Ask in rounds. Each round holds every question that can be answered now,
numbered, each with a recommended answer: their own sentence quoted where they
gave one, otherwise marked "my proposal:". Then wait. Questions that depend on
an open answer go in a later round. Look up facts yourself, and ask only for
decisions.

1. **The center.** What is the experience at the center, in a sentence or two?
   Then for each claim: is this true no matter what gets built? Yes goes to
   Core. Anything else goes to the possibility space with no more questions.
   Claims that fight, or that they doubt, go to Open tensions.
2. **The invariants.** Why does each hold? What is this deliberately not? What
   does reality impose (a platform rule, a physical limit, a law)?
3. **Tensions.** Where do two possibilities fight? Name it and stop. Never ask
   them to pick a side. "I don't know" is an answer: record it as a tension.

Rules for every round:

- **Nothing enters Core until the user confirms it.** A proposal of yours never
  goes in as written. Their confirmation or rewording does.
- **Never change their wording without reading the change back** and asking.
- **Keep every claim.** Loose or contradictory is fine in the possibility
  space. Do not add claims, and do not ask what is likely, important, or first.
- **A "how"** (a library, a layout, a sequence) stays out. Say so and ask what
  it is for: the reason usually belongs.
- **Status and order** ("first", "phase two", "TBD") stay out. They belong to
  phases and issues. What is under a "TBD" is usually a tension.
- **If they only agreed for a whole round**, say so, and ask whether these are
  really their views.

You are done when every claim has a home and every invariant has a reason.

## 4. Write it

Write `VISION.md` at the repo root in the guide's shape. Present tense, plain
words, no "should" or "will". No libraries, file layout, tasks, status, order,
or dates. If a confirmed line breaks that, read it back with the reason. Do not
drop it silently.

Show the whole file and take corrections in their words until they say it is
right. In a revision, every line they did not raise stays exactly as it was. If
Core changes, say so, and say whether it should land by an issue or a quickfix.

Leave it uncommitted and say so. Committing is the user's act.
`/gnadd quickfix` fits a new file, since the size limit exempts it.

## 5. Two offers

One at a time, and only on a yes:

1. **Open the first phase?** Ask only if `gnadd.sh phase status` prints
   `phase=none`. Take what it is trying to find out and what ends it in their
   words:

   ```bash
   bash "<skill-dir>/gnadd.sh" phase open "<title>" --description "<their words>"
   ```

   `PHASE_OPEN`: one is open already, so leave it. `PHASE_CREATE_FAILED`:
   report it.
2. **Write the first issue?** Read [new-issue.md](new-issue.md) and follow it.

A no ends it. Report the path, how many invariants and tensions it holds, and
what they chose.
