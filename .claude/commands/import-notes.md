---
description: File quick notes from import/ into zoox-notebook or mike-notes, after Mike approves a plan
model: sonnet
---

File the quick notes waiting in `import/` (at the vault root) into the right place. Mike captures these in a hurry with the Hyper+J box, so they are rough: short lines, fragments, no titles.

## 1. Read

- List `import/*.md`, oldest first. If there are none, say "Nothing in import/." and stop.
- Each filename is `YYYY-MM-DD HHMM.md` (sometimes with ` 2`, ` 3` after it): the date and time Mike wrote the note. Call that date the note's **day**.
- Read `zoox-notebook/CLAUDE.md`, `mike-notes/CLAUDE.md`, and both `index.md` files so you know the layout and existing notes.

## 2. Decide where each piece goes

Split a note into pieces when its lines belong in different places.

Repo:

- Anything about Zoox (work, projects, systems, people, tickets, meetings) goes to `zoox-notebook`.
- General knowledge with nothing Zoox-specific goes to `mike-notes`.
- When in doubt, `zoox-notebook`.

Destination inside `zoox-notebook`:

- Meeting notes: a new note in `meetings/`, named `<topic>_<DDMonYYYY>.md` like the existing ones, or appended to an existing meeting note on the same topic and day.
- Details about a project: append to the matching note in `projects/<project>/`, under a dated heading (`### YYYY-MM-DD`).
- How-it-works knowledge: `knowledge/<topic>/`, appended or new.
- Action items: `- [ ] #todo ...` in the **day's** daily note, under `## Log`, after the existing bullets. Keep any due date Mike wrote as `📅 YYYY-MM-DD`.
- Waiting on someone, blockers, open questions: the **day's** daily note, `## Open Loops`.
- Anything that fits nowhere else: a bullet in the **day's** daily note, `## Log`.
- Whenever a piece goes to a note outside the journal, also add a Log bullet in the **day's** daily note linking to it (`- Notes from <topic>: [[note]]`).

The day's daily note is `zoox-notebook/journal/YYYY/MM-MMMM/YYYY-MM-DD.md`. If it does not exist, create it from `zoox-notebook/templates/daily.md`, replacing `{{date:dddd, MMMM D, YYYY}}` with the day. Leave the `{{query.file...}}` placeholders as they are.

Destination inside `mike-notes`: append to the matching topic note, or create a new one. Do not link it from the Zoox journal.

If you cannot place a piece with confidence, mark it **unsure** in the plan and say what you would need to know. Never guess silently.

## 3. Show the plan and wait

Show one numbered entry per import file:

```
1. import/2026-10-27 1432.md
   a. zoox-notebook/meetings/zmnt_sync_27Oct2026.md (new): meeting notes, 4 lines
   b. journal 2026-10-27, To Do: "- [ ] #todo send Robert the API doc"
   c. journal 2026-10-27, Log: link to [[zmnt_sync_27Oct2026]]
   d. unsure: "ask about the thing" (no context for which project)
```

Quote the exact lines that will be written to the journal. For other notes, summarize what is written.

Then stop and wait for Mike. He may approve everything, approve some entries ("do 1 and 3"), change some ("put 2b in projects/zmnt"), or decline. Revise and show the plan again if he asks for changes. Do not write anything before he approves.

## 4. File what was approved

For each approved import file:

1. Write every piece. Keep Mike's wording. Light cleanup only (bullets, obvious typos); never add facts he did not write. New notes get `status: draft` in frontmatter.
2. Follow each repo's `CLAUDE.md`: update its `index.md` for new notes and add a `log.md` line (the log line date is today).
3. Delete the import file only after all of its pieces are written.

Declined or unsure-and-unresolved files stay in `import/` untouched.

Then commit:

- `zoox-notebook`: `git pull --rebase`, commit (`import-notes: <short summary>`), `git push`. If the rebase conflicts, stop and tell Mike.
- `mike-notes`: commit only. Mike pushes.
- The root repo: nothing to commit (`import/` is ignored).

## 5. Report

List where each piece went, as wikilinks, and anything left in `import/` and why.
