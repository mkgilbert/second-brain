---
type: design
title: Obsidian vault setup design
timestamp: 2026-10-20
status: draft
---

# Obsidian vault setup design

## Intent

Replace three disconnected places for work notes (the `journal` repo, the `notes` repo, and the `zc_ai_diary` repo) and a separate Obsidian vault with one Obsidian vault, `~/projects/second-brain`, that:

- Keeps Zoox IP and personal knowledge in separate git repos with separate remotes, so leaving Zoox means deleting one folder and losing nothing personal.
- Lets notes link to each other across both repos with wikilinks.
- Makes the work repo usable from any machine (laptop, VDI, big server, others) for quick logging, and from Claude Code for automated edits.
- Keeps the daily journal hand-written in Obsidian on the laptop. Writing it by hand is how Mike remembers the work. AI reads, indexes, and summarizes; it does not ghostwrite the journal.

Source of the general idea: Google Doc "Second Brain Workflow for AI Projects" (a Gemini conversation). Its ideas were adapted, not adopted as-is. Directory names and several structural choices below differ from it on purpose.

## Goals

- One vault, three git repos: a root meta repo plus two nested, independent repos.
- All Zoox work content consolidated in one repo (`zoox-notebook`), sorted into folders.
- Every old journal entry, back to 2022, migrated into one daily-note layout.
- A quick-log command usable from any work machine.
- Each content repo has an `index.md` and `log.md` that stay current, maintained by Claude.

## Non-goals

- Creating or pushing the root repo to GitHub. Initialize locally only.
- Renaming the `notes` repo on git.zooxlabs.com to `notebook`. Mike does that himself, later. Local directory name does not depend on it.
- Reorganizing `mike-notes` content. This includes Zoox-related files already in `mike-notes` (for example `itproj-16512-write-guard-notes.md`); Mike decided to leave them alone.
- The loose files in `~/projects/notes/` (its own Obsidian vault: `2025-06-13.md`, `2025-06-16.md`, stock notes, `Pomodoro GOALS for Today.md`, screenshots). Leave that vault and its files alone; do not migrate them.
- Preserving git history of the `journal` repo.
- Phase 2 (`zc_ai_diary` import) is designed here but not executed until Mike says the in-flight branch is merged.

## Anti-goals

- Personal content landing on Zoox machines, or Zoox content landing in a personal remote. The root repo must contain no Zoox content.
- Losing journal content during migration. Anything ambiguous gets flagged to Mike, not silently resolved.
- Breaking existing git history of `notes` (use `git mv`).
- AI-written journal entries.

## Layout

```
~/projects/second-brain/          # root git repo, local only for now (later: Mike's personal GitHub)
├── .gitignore                    # ignores /mike-notes/, /zoox-notebook/, Obsidian workspace/cache, .DS_Store
├── .obsidian/                    # vault config, tracked here
├── CLAUDE.md                     # vault-wide rules; rewritten for this layout
├── docs/                         # this design and future vault docs
├── mike-notes/                   # git repo: github.com:mkgilbert/notes.git (currently ~/projects/notes/mike_notes)
└── zoox-notebook/                # git repo: git.zooxlabs.com:mgilbert/notes.git (currently ~/projects/notes/zoox_notes)
```

How the two nested repos get into the vault: builder's call between moving the existing checkouts (`mv`) or fresh clones. Either way the old paths `~/projects/notes/zoox_notes` and `~/projects/notes/mike_notes` must not be left as stale duplicate checkouts with unpushed work. Check `git status` and unpushed commits before moving.

Delete `concepts/` (tutorial leftover). The old OKF-specific rules in `CLAUDE.md` go away; keep the parts that still apply (wikilinks, frontmatter, no invented facts, plain punctuation, no em dashes, update links on rename).

### zoox-notebook layout

```
zoox-notebook/
├── CLAUDE.md                 # rules for Claude in this repo (works without the root repo)
├── index.md                  # table of contents
├── log.md                    # append-only change log
├── journal/YYYY/MM-MMMM/YYYY-MM-DD.md
├── projects/                 # bmi/, zoox-cache/, quobyte/, zmnt/, ...
├── knowledge/                # topic folders: storage/, quobyte/, z3/, networking/, tools/, ...
├── incidents/                # one-off troubleshooting write-ups
├── meetings/                 # dated meeting and training notes
├── people/                   # interviews/, perf_evals/, oneonone.md
├── scratchpads/              # one file per machine, written by qlog
├── templates/                # daily note template
├── scripts/                  # qlog, copy_to_gdrive.sh
└── images/
```

Exact topic folders under `knowledge/` and which loose file goes where: builder's call, following the categories above. Present the full move list to Mike before executing.

## Root repo

- Tracks `.obsidian/`, `CLAUDE.md`, `docs/`, `.gitignore`.
- `.gitignore` excludes the nested repos, `.obsidian/workspace*.json`, `.obsidian/cache/`, `.DS_Store`.
- Only used on the laptop. Work servers never clone it.
- No `sync.sh` or `bootstrap.sh` (the Google Doc suggested them; dropped because servers only clone `zoox-notebook`).

### Obsidian config

- Core plugins already on in the vault: daily notes, templates, bases, properties, canvas, and others.
- Daily notes: folder `zoox-notebook/journal`, format `YYYY/MM-MMMM/YYYY-MM-DD`, template `zoox-notebook/templates/daily.md`.
- Carry over the community plugins from the old journal vault (`~/projects/journal/.obsidian/`): `obsidian-tasks-plugin`, `dataview`, `templater-obsidian`, `terminal`. Existing journal entries use Tasks syntax (`#todo`, `📅`, `✅`), so Tasks must work. Copy their settings too.
- Obsidian Sync core plugin is enabled but has no remote configured. Turn it off (`"sync": false` in `core-plugins.json`) before any Zoox content enters the vault. Git is the only sync mechanism. (My call.)

## Daily journal

### Going forward

- One note per day, created from Obsidian on the laptop with the Daily Notes hotkey.
- Template `templates/daily.md` has three sections: `## Focus`, `## Log`, `## Open Loops`.
- Project tags: Obsidian tags (`#cache`, `#zmnt`, ...). Links to project notes (`[[zoox-cache]]`) are also fine.

### Migration of the `journal` repo (`~/projects/journal`)

Source formats found:

| Source | Format | Destination |
|---|---|---|
| `2022.org` .. `2025.org` | Org: `* Month`, `** Mon 1/6` day headings, `*** <tag> entry`, `DONE` + `CLOSED:` items, `[X]` checkboxes | split per day |
| `2025/2025.md` | pandoc conversion of `2025.org`, likely redundant | use only to fill gaps |
| `2025/August.md` .. `2025/December.md`, `2026/January.md` .. `2026/October.md` | monthly Markdown, `# Thu 10/1` day headings | split per day |
| `2025/2025-06-13.md` etc. | already daily | move |
| `2025-11-20.md` (top level) | empty | drop |

Rules:

- Each day becomes `journal/YYYY/MM-MMMM/YYYY-MM-DD.md`. Year comes from the file or section; day headings carry only month/day.
- Range headings (about 11, for example `# Mon 8/3 - Fri 8/7`, `# Wed 12/17 - Wed 12/31`) go into the first day's file, keeping the original range heading text at the top. (Mike's decision.)
- Org to Markdown: headings flattened to bullets in the day file; `DONE ... CLOSED: [date]` becomes `- [x] ... ✅ YYYY-MM-DD` (Tasks syntax); `TODO` becomes `- [ ]`; `[X]`/`[ ]` checkboxes become Markdown tasks.
- Org tags `<tag>` become Obsidian tags using the legend at the top of each org file. Mapping: `<cache>`→`#cache`, `<int>`→`#interrupt`, `<zmnt>`→`#zmnt`, `<oc>`→`#oncall`, `<pe>`→`#pe`, `<qbs>`→`#qbs`, `<zest>`→`#zest`, `<lo>`→`#liftoff`, `<hack>`→`#hackathon`. Builder: read the legend in every org file (they may differ by year) and extend the map; keep `#pe` because newer Markdown entries already use it. Known oddities: 2023 used `<dep>` for storage deprecation where 2024-2025 use `<cache>`; one-off tags like `<tcs03>`, `<qbclient-salt>`; code false positives like `<type>`, `<region>` inside entries must not become tags. Show Mike the final map before converting.
- If the same day exists in more than one source, the Markdown version wins; content only present in the org version is merged in. Every merged day is listed in a report for Mike to review.
- Content is copied, not rewritten. No summarizing.
- One commit in `zoox-notebook`. No journal history is imported.

### Other files in `journal`

| File | Action |
|---|---|
| `Tasks.md` | leave behind |
| `.obsidian/` | leave behind (vault config moves to root; plugins copied as above) |
| `~/scratch/zoox-cache` | empty, untracked; leave behind |
| `Base 2025.base`, `Untitled.base` | empty table views; drop |
| `Zoox Cache Namespaces Diagram.canvas` | `projects/zoox-cache/` |
| `zoox_cache_cert_orchestration.md` | `projects/zoox-cache/` |
| `copy_to_gdrive.sh` | `scripts/`; update to walk `journal/**` instead of `*.org` + top-level `*.md` |
| `2026/H1-2026-Self-Review-*.md`, `2026/H1_2026_Slack_Summary.md` | `people/perf_evals/2026/` |

`journal` has uncommitted changes (`.obsidian/*`, `2025/September.md`, `Tasks.md`). Migrate from the working tree, so the uncommitted `September.md` edits are included. Do not commit or push anything in `journal`. Retiring the upstream `journal` repo is Mike's call later.

## Notes repo reorganization

- Sort the ~45 loose top-level files into the layout above. Use `git mv`.
- Existing `projects/` subfolders stay; loose quobyte project files under `projects/` move into `projects/quobyte/`.
- `quobyte_upgrade.md` exists at top level and in `projects/`. Duplicate note names make wikilinks ambiguous. Compare both and ask Mike whether to merge or rename.
- Unique filenames apply only to linkable topic notes (wikilinks resolve by name). Exempt: generated or structural files such as perf-eval `self_1.md`, `feedback_1.md`, `jira_summary.md`, `aggregated_review_summary.md`, archive copies like `sasken_archive/design.md`, and each repo's `index.md`, `log.md`, `CLAUDE.md`. Cross-repo collisions (`pagerduty.md`, `truenas.md`, `web.md`, `zoox_cache_mock_interview_answers.md`) are resolved by renaming on the `zoox-notebook` side only (for example a `zoox-` prefix), never in `mike-notes`. (My call.)
- Internal links are almost all external URLs; the one wikilink (`[[z3]]`) and in-page anchors survive moves. Re-check with `rg '\[\['` after.
- `random_storage_notes.txt`, `.claude/`: builder's call on placement; keep `.claude/` at repo root.

## Index and log

In both `zoox-notebook` and `mike-notes`:

- `index.md`: one line per note or project, grouped by top-level folder, as wikilinks with a short description. Journal days are not listed individually; link the `journal/` folder or a year.
- `log.md`: append-only, newest first, one dated line per change (`- 2026-10-20: added [[zmnt-design]]`).
- Each repo's `CLAUDE.md` tells Claude to update both whenever it adds, moves, or substantially changes notes.

## Claude rules

Each content repo's `CLAUDE.md` must stand alone (the root repo is absent on servers). It covers: layout, where new things go, index/log upkeep, wikilinks, frontmatter, and git behavior:

- In `zoox-notebook`, Claude commits and pushes immediately after each change: `git pull --rebase`, commit, push. On rebase conflict, stop and tell Mike; never force-push.
- Claude never writes into `journal/` day files except when Mike asks. It may read them for summaries.

## qlog

- `zoox-notebook/scripts/qlog`: a shell script, put on `PATH` by `scripts/install.sh` (below).
- `qlog "message"` does: `git pull --rebase`, append `### YYYY-MM-DD HH:MM` plus the message to `scratchpads/<short-hostname>.md`, commit, push.
- Per-machine files avoid conflicts between machines.
- Works without Obsidian or the root repo.
- Repo location: qlog resolves its own real path through the symlink and derives the repo root from it. No env var or per-machine config.
- Must run under both zsh and bash users (it is a standalone script with a bash shebang, so the caller's shell does not matter).

### install.sh

`zoox-notebook/scripts/install.sh`, run once per machine (Mike's requirement: no manual PATH setup).

- Symlinks every executable in `scripts/` (except itself) into `~/.local/bin`, creating the directory if needed. Symlink, not copy, so `git pull` updates the tools. (My call.)
- Idempotent: rerunning is safe; existing correct links are left alone; an existing non-link file with the same name is not overwritten (report it).
- If `~/.local/bin` is not on `PATH`, append one guarded line (`case ":$PATH:"` check) to `~/.zshrc` and `~/.bashrc`, creating them if absent, only if the line is not already there.
- If an rc file is a symlink (for example into a dotfiles repo, as on the laptop), do not edit it; print the line for Mike to add. (Mike's decision.)
- Prints a summary of what it linked and changed.

## Phase 2: zc_ai_diary (deferred)

- Source: `~/projects/IT/zc_ai_diary` (not `~/projects/zc_ai_diary`, which is stale). About 64 commits, branch `main`.
- Blocked until Mike's in-flight upstream branch is merged.
- Import with history into `zoox-notebook/projects/zoox-cache/` (for example `git subtree add --prefix` or `read-tree` merge). It merges into the existing `projects/zoox-cache/` folder; resolve name collisions with Mike.
- After import, the diary upstream is retired by Mike.

## Order of work (phase 1)

1. Root repo: `git init`, `.gitignore`, delete `concepts/`, rewrite `CLAUDE.md`, commit this doc.
2. Bring `zoox-notebook` and `mike-notes` into the vault.
3. Reorganize `zoox-notebook` (present move list first).
4. Migrate the journal (present tag map first; deliver merge report after).
5. Obsidian config: daily notes, templates, community plugins.
6. `index.md`, `log.md`, `CLAUDE.md` in both repos.
7. `qlog`, `install.sh`, and `copy_to_gdrive.sh`.
8. Commit and push `zoox-notebook` and `mike-notes` after Mike reviews.

## Left to the builder

- Exact `knowledge/` subfolders and per-file placement (approved by Mike via move list).
- Move vs re-clone of the nested repos.
- Org-to-Markdown conversion tooling.
- Internals of qlog and install.sh beyond the behavior above.
