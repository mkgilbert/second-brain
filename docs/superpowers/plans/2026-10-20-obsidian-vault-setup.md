# Obsidian Vault Setup (Phase 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn `~/projects/second-brain` into a root git repo holding the `mike-notes` and `zoox-notebook` repos, with the old journal migrated into daily notes, the notes repo sorted into folders, and `qlog` installable on any machine.

**Architecture:** Root repo tracks only vault config, docs, and the one-off migration tool. Two nested repos are git-ignored by the root and keep their own remotes. Journal migration is a tested Python tool in the root repo (contains no Zoox content) that writes into `zoox-notebook/journal/`. `qlog` and `install.sh` live in `zoox-notebook/scripts/` so work machines need only that repo.

**Tech Stack:** git, bash, Python 3.11 + pytest (via `uv run --with pytest`), Obsidian core plugins + Tasks/Dataview/Templater/Terminal, shellcheck.

**Spec:** `docs/2026-10-20-obsidian-vault-setup-design.md`

## Global Constraints

- Never use `find`; use `fd` and `rg`.
- Root repo must contain no Zoox content. Local only: no remote, no push.
- Do not modify, commit, or push anything in `~/projects/journal`. Read its working tree (includes uncommitted `2025/September.md`).
- Do not touch the loose files in `~/projects/notes/` or the content of `mike-notes` (only add `index.md`, `log.md`, `CLAUDE.md`).
- Moves inside `zoox-notebook` use `git mv`.
- Journal content is copied, never summarized or rewritten.
- Daily path: `journal/YYYY/MM-MMMM/YYYY-MM-DD.md` (e.g. `journal/2026/10-October/2026-10-20.md`).
- Range headings go into the first day's file, original heading text kept at top.
- Markdown source wins over org; org-only lines are merged in; every merged day is reported.
- Obsidian Sync off before Zoox content enters the vault.
- Unique filenames only for linkable topic notes; cross-repo collisions renamed on the `zoox-notebook` side only.
- Writing style in notes and CLAUDE.md files: plain punctuation, no em dashes, wikilinks for internal links.
- Pushes of `zoox-notebook` and `mike-notes` happen only in Task 9, after Mike reviews.

## Review Focus

- `qlog` run while the repo has other uncommitted edits: must commit only the scratchpad file and still pull (`--autostash`). Test in Task 6.
- `qlog` offline / push fails: entry stays committed locally, clear message, non-zero exit. Test in Task 6.
- `install.sh` where `~/.local/bin/qlog` is a regular file, or rc file is a symlink: nothing overwritten or edited, message printed. Test in Task 6.
- Org body text containing `<type>`-style text: only leading headline tags in the tag map become tags. Test in Task 4.
- Two sources for the same day with near-identical lines (whitespace differences): no duplicate lines after merge. Test in Task 4.

## File Structure

Root repo (`~/projects/second-brain`):
- `.gitignore`, `CLAUDE.md` (rewritten), `.obsidian/*.json`, `.obsidian/plugins/` (copied)
- `tools/journal_migrate/migrate.py`: parsing, merging, writing, CLI
- `tools/journal_migrate/test_migrate.py`: pytest suite
- `tools/journal_migrate/tag_map.json`: approved tag map

`zoox-notebook`:
- `CLAUDE.md`, `index.md`, `log.md`
- `journal/**`, `projects/**`, `knowledge/**`, `incidents/`, `meetings/`, `people/**`, `scratchpads/`, `templates/daily.md`, `images/`
- `scripts/qlog`, `scripts/install.sh`, `scripts/copy_to_gdrive.sh`
- `scripts/tests/test_scripts.sh`

`mike-notes`: `CLAUDE.md`, `index.md`, `log.md` (see Task 8 decision on existing `claude.md`).

---

### Task 1: Root repo

**Files:**
- Create: `.gitignore`
- Modify: `CLAUDE.md` (full rewrite), `.obsidian/core-plugins.json` (`"sync": false`)
- Delete: `concepts/`

- [ ] **Step 1:** `git init -b main` in `~/projects/second-brain`.
- [ ] **Step 2:** Write `.gitignore` with exactly: `/mike-notes/`, `/zoox-notebook/`, `.obsidian/workspace.json`, `.obsidian/workspace-mobile.json`, `.obsidian/cache/`, `.DS_Store`, `__pycache__/`, `.pytest_cache/`.
- [ ] **Step 3:** Set `"sync": false` in `.obsidian/core-plugins.json`; delete `concepts/`.
- [ ] **Step 4:** Rewrite `CLAUDE.md`: vault purpose, the three-repo layout and remotes, IP boundary rule (Zoox content only in `zoox-notebook`), each nested repo has its own `CLAUDE.md` that governs work inside it, kept conventions (wikilinks, frontmatter properties, no invented facts, plain punctuation, no em dashes, `rg '\[\[Old Name'` before renames, daily notes location). Drop OKF `concepts/` rules.
- [ ] **Step 5: Verify**

Run: `mkdir -p zoox-notebook mike-notes && touch zoox-notebook/x mike-notes/x && git check-ignore zoox-notebook/x mike-notes/x .obsidian/workspace.json; rm -r zoox-notebook mike-notes`
Expected: all three paths printed.

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -m "Initialize second-brain vault root"
```

### Task 2: Bring nested repos into the vault

- [ ] **Step 1:** Confirm clean and fully pushed: `git -C <repo> status --short` empty and `git -C <repo> log @{u}..HEAD` empty for `~/projects/notes/zoox_notes` and `~/projects/notes/mike_notes`. Stop and tell Mike if not.
- [ ] **Step 2:** `mv ~/projects/notes/zoox_notes ~/projects/second-brain/zoox-notebook` and `mv ~/projects/notes/mike_notes ~/projects/second-brain/mike-notes`. Leave everything else in `~/projects/notes/` untouched.
- [ ] **Step 3: Verify**

Run: `git -C zoox-notebook remote get-url origin; git -C mike-notes remote get-url origin; git status --short`
Expected: `git@git.zooxlabs.com:mgilbert/notes.git`, `git@github.com:mkgilbert/notes.git`, root status empty.

### Task 3: Reorganize zoox-notebook

**Files:** moves only, in `zoox-notebook/`.

- [ ] **Step 1:** Produce a move list (`old -> new`) for every top-level file and folder into the spec layout (`projects/`, `knowledge/<topic>/`, `incidents/`, `meetings/`, `people/`, `images/`). Rules: `interviews/`, `perf_evals/`, `oneonone.md` go to `people/`; loose `projects/quobyte*.md` go to `projects/quobyte/`; `zmnt*.md` go to `projects/zmnt/`; `.claude/` stays at root. Include proposed renames for cross-repo collisions (`pagerduty.md`, `truenas.md`, `web.md`, `zoox_cache_mock_interview_answers.md`) with a `zoox-` prefix. Include the `quobyte_upgrade.md` duplicate with a diff summary of both copies.
- [ ] **Step 2: Gate.** Show Mike the move list and the `quobyte_upgrade.md` question. Wait for approval.
- [ ] **Step 3:** Apply with `git mv`.
- [ ] **Step 4: Verify**

Run: `ls zoox-notebook` and `rg -n '\[\[' zoox-notebook --glob '*.md'`
Expected: top level contains only spec folders plus `.claude/`; every wikilink target resolves to an existing note name (check each by `fd`).

Run: `fd -t f -e md . zoox-notebook mike-notes -x basename | sort | uniq -d`
Expected: only exempt names (perf-eval `self_1.md`, `feedback_1.md`, `jira_summary.md`, `aggregated_review_summary.md`, `design.md` in `sasken_archive`).

- [ ] **Step 5: Commit** in `zoox-notebook`: `git commit -m "Reorganize notes into folders"` (no push).

### Task 4: Journal migration tool (TDD)

**Files:**
- Create: `tools/journal_migrate/migrate.py`, `tools/journal_migrate/test_migrate.py`

**Interfaces (Produces, used by Task 5):**
- `Day = datetime.date`; `Entries = dict[Day, list[str]]` (lines of Markdown, no trailing newlines)
- `parse_org(text: str, year: int, tag_map: dict[str, str]) -> Entries`
- `parse_md(text: str, year: int, month: int | None) -> Entries` (monthly file: `month` from filename; daily file: pass the date via `parse_daily_md`)
- `parse_daily_md(text: str, day: Day) -> Entries`
- `find_org_tags(text: str) -> collections.Counter[str]`
- `merge(primary: Entries, secondary: Entries) -> tuple[Entries, list[Day]]` (returns merged entries and days where secondary lines were added)
- `day_path(root: pathlib.Path, day: Day) -> pathlib.Path`
- CLI: `python migrate.py tags --src DIR` prints `tag<TAB>count` for every org headline tag; `python migrate.py run --src DIR --dest DIR --tag-map FILE --report FILE` writes day files and the report. `run` refuses if any day file already exists.

Run tests with: `uv run --with pytest pytest tools/journal_migrate -v`

- [ ] **Step 1: Write failing tests** in `test_migrate.py`:

```python
TAGS = {"cache": "cache", "int": "interrupt", "pe": "pe"}

def test_org_day_headline_and_tag():
    e = parse_org("* January\n** Mon 1/6\n*** <cache> Fixed it\n", 2025, TAGS)
    assert e[date(2025, 1, 6)] == ["- #cache Fixed it"]

def test_org_body_angle_text_not_tagged():
    e = parse_org("* March\n** Tue 3/4\n*** <int> look at <type> param\n", 2025, TAGS)
    assert e[date(2025, 3, 4)] == ["- #interrupt look at <type> param"]

def test_org_unknown_leading_tag_left_verbatim():
    e = parse_org("* March\n** Tue 3/4\n*** <zzz> thing\n", 2025, TAGS)
    assert e[date(2025, 3, 4)] == ["- <zzz> thing"]

def test_org_done_closed_becomes_task():
    src = "* January\n** Fri 1/10\n*** DONE post results\nCLOSED: [2025-01-13 Mon 10:05]\n"
    assert parse_org(src, 2025, TAGS)[date(2025, 1, 10)] == ["- [x] post results ✅ 2025-01-13"]

def test_org_todo_and_checkboxes():
    src = "* June\n** Mon 6/27\n*** TODO setup [1/2]\n    * [X] zsh\n    * [ ] tmux\n"
    assert parse_org(src, 2022, {})[date(2022, 6, 27)] == [
        "- [ ] setup [1/2]", "\t- [x] zsh", "\t- [ ] tmux"]

def test_org_deeper_headline_indents():
    src = "* May\n** Wed 5/7\n*** a\n**** b\n"
    assert parse_org(src, 2025, {})[date(2025, 5, 7)] == ["- a", "\t- b"]

def test_org_inline_markup():
    src = "* May\n** Wed 5/7\n*** see ~foo~ and =bar= at [[https://x.y][link]]\n"
    assert parse_org(src, 2025, {})[date(2025, 5, 7)] == ["- see `foo` and `bar` at [link](https://x.y)"]

def test_org_title_and_legend_ignored():
    src = "#+TITLE: Journal 2025\nProjects:\n<cache> = Storage\n\n* January\n** Mon 1/6\n*** x\n"
    assert list(parse_org(src, 2025, TAGS)) == [date(2025, 1, 6)]

def test_md_monthly_split():
    e = parse_md("# Thu 10/1\n- a\n# Fri 10/2\n- b\n", 2026, 10)
    assert e == {date(2026, 10, 1): ["- a"], date(2026, 10, 2): ["- b"]}

def test_md_range_heading_goes_to_first_day():
    e = parse_md("# Mon 8/3 - Fri 8/7\n- vacation\n", 2026, 8)
    assert e == {date(2026, 8, 3): ["# Mon 8/3 - Fri 8/7", "- vacation"]}

def test_md_range_across_year_end_uses_file_year():
    e = parse_md("# Wed 12/17 - Wed 12/31\n- x\n", 2025, 12)
    assert list(e) == [date(2025, 12, 17)]

def test_merge_primary_wins_secondary_only_lines_added():
    d = date(2025, 6, 13)
    merged, days = merge({d: ["- a", "- b"]}, {d: ["- a", "- c"]})
    assert merged[d] == ["- a", "- b", "", "## From org journal", "- c"] and days == [d]

def test_merge_ignores_whitespace_differences():
    d = date(2025, 6, 13)
    merged, days = merge({d: ["- a  b"]}, {d: ["-  a b "]})
    assert merged[d] == ["- a  b"] and days == []

def test_merge_secondary_only_day_copied_unreported():
    d = date(2024, 1, 2)
    merged, days = merge({}, {d: ["- x"]})
    assert merged[d] == ["- x"] and days == []

def test_day_path():
    assert day_path(Path("j"), date(2026, 10, 20)) == Path("j/2026/10-October/2026-10-20.md")

def test_find_org_tags_only_leading():
    assert find_org_tags("*** <cache> <hack> a <type>\n") == Counter({"cache": 1, "hack": 1})
```

- [ ] **Step 2: Run tests, expect FAIL** (import errors).
- [ ] **Step 3: Implement `migrate.py`.** Org: `* Month` sets month; `** <Dow> M/D` starts a day; `***` is level 0 bullet, each extra `*` adds one tab; leading `<tag>` tokens (one or more) mapped via `tag_map`, unknown left verbatim; `DONE`/`TODO` keywords become `[x]`/`[ ]`; a `CLOSED: [YYYY-MM-DD ...]` line attaches ` ✅ YYYY-MM-DD` to the previous task line; `* [X]`/`- [ ]` list items keep relative indentation as tabs (4 spaces = 1 tab, minimum one tab under a headline); other body lines become indented continuation lines under the current bullet; drop `:PROPERTIES:` drawers and `#+` lines; inline `~x~`/`=x=` to backticks and `[[url][text]]` to `[text](url)`. Markdown: day heading regex `^# \w{3} (\d{1,2})/(\d{1,2})( - .*)?$`; range headings keep the heading line. Merge compares lines with whitespace collapsed. `run` merge order: daily md and monthly md are primary (daily md first if both exist for a day, same merge rule); each `<year>.org` is secondary; `2025/2025.md` is skipped (lossy pandoc copy of `2025.org`), but the report lists any day in it absent from all other sources. Report lists: merged days with paths, skipped files, days from `2025.md` not found elsewhere, unknown tags left verbatim.
- [ ] **Step 4: Run tests, expect PASS.**
- [ ] **Step 5: Commit** in root: `git add tools && git commit -m "Add journal migration tool"`.

### Task 5: Run the journal migration

**Files:** `zoox-notebook/journal/**`, `tools/journal_migrate/tag_map.json`, plus moved non-journal files.

- [ ] **Step 1:** `python tools/journal_migrate/migrate.py tags --src ~/projects/journal`; read the legends at the top of each `*.org`. Draft `tag_map.json` using the spec mapping (`cache→cache, int→interrupt, zmnt→zmnt, oc→oncall, pe→pe, qbs→qbs, zest→zest, lo→liftoff, hack→hackathon`), extended for every other tag found (`dep`, `tcs03`, `qbclient-salt`, ...). Note that 2023 `<dep>` and 2024-2025 `<cache>` both mean storage deprecation.
- [ ] **Step 2: Gate.** Show Mike the map with counts. Wait for approval.
- [ ] **Step 3:** `python tools/journal_migrate/migrate.py run --src ~/projects/journal --dest zoox-notebook/journal --tag-map tools/journal_migrate/tag_map.json --report /tmp/journal-migration-report.md`
- [ ] **Step 4:** Copy non-journal files: canvas and `zoox_cache_cert_orchestration.md` to `zoox-notebook/projects/zoox-cache/`; `copy_to_gdrive.sh` to `zoox-notebook/scripts/`; `2026/H1-2026-Self-Review-Final.md`, `2026/H1-2026-Self-Review-Updated.md`, `2026/H1_2026_Slack_Summary.md` to `zoox-notebook/people/perf_evals/2026/`. Skip `Tasks.md`, `.obsidian/`, `~/scratch`, `*.base`, `2025-11-20.md`.
- [ ] **Step 5: Verify**

Run: `fd -t f -e md . zoox-notebook/journal | wc -l` and `rg -c '^\*\* \w{3} \d' ~/projects/journal/*.org` plus count of `^# \w{3} \d` headings in monthly md plus daily md count.
Expected: file count equals the number of distinct days across sources (the tool prints this number; they match).

Run: `rg -n '<(cache|int|zmnt|oc|pe|qbs|zest|lo|hack)>' zoox-notebook/journal`
Expected: no leading-position matches.

- [ ] **Step 6: Gate.** Give Mike the report; he spot-checks merged days in Obsidian.
- [ ] **Step 7: Commit** in `zoox-notebook`: `git add journal projects people scripts && git commit -m "Migrate journal into daily notes"`; in root: commit `tag_map.json`.

### Task 6: qlog and install.sh (TDD)

**Files:**
- Create: `zoox-notebook/scripts/qlog`, `zoox-notebook/scripts/install.sh`, `zoox-notebook/scripts/tests/test_scripts.sh`

**Interfaces:**
- `qlog MESSAGE...`: no args → usage on stderr, exit 2. Repo root = parent of the directory of `qlog`'s resolved real path (resolve symlinks portably on macOS and Linux). Steps: `git pull --rebase --autostash` (failure → warn, continue), append `\n### YYYY-MM-DD HH:MM\n<message>\n` to `scratchpads/$(hostname -s).md`, `git add` that file, `git commit -m "qlog: <host>" -- <file>`, `git push`. Push failure → stderr `logged locally; push failed`, exit 1.
- `install.sh`: links each top-level executable file in `scripts/` except `install.sh` to `~/.local/bin/<name>`. Existing correct link: no-op. Existing non-link file or link elsewhere: print `skip <name>: exists`, leave it. If `~/.local/bin` not on `PATH`: for each of `~/.zshrc`, `~/.bashrc`: if symlink, print `skip <rc>: symlink; add: <line>`; else append `<line>` once (create file if missing). `<line>` = `case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac`. Prints summary.

Tests run with: `bash zoox-notebook/scripts/tests/test_scripts.sh` (plain bash, each test in a fresh `mktemp -d` with its own `HOME`, a bare repo as `origin`, and a clone containing a copy of `scripts/`).

- [ ] **Step 1: Write failing tests:**
  - `test_qlog_appends_commits_pushes`: after `qlog hello world`, origin's `main` has a commit whose `scratchpads/<host>.md` ends with `hello world` under a `### ` timestamp heading.
  - `test_qlog_commits_only_scratchpad`: with an uncommitted edit to `index.md`, after `qlog x`, the last commit touches only the scratchpad and `index.md` is still modified.
  - `test_qlog_push_failure`: origin removed, `qlog x` exits 1, stderr contains `push failed`, local log has the commit.
  - `test_qlog_no_args`: exits 2.
  - `test_qlog_via_symlink`: invoked through a symlink in another dir, writes into the clone.
  - `test_install_links_and_idempotent`: run twice; `~/.local/bin/qlog` is a symlink to the clone's `scripts/qlog`; `install.sh` not linked; second run changes nothing.
  - `test_install_skips_existing_file`: regular file at `~/.local/bin/qlog` untouched, output contains `skip qlog`.
  - `test_install_path_line_once`: with `PATH` lacking `~/.local/bin`, two runs leave exactly one PATH line in `~/.zshrc` and in `~/.bashrc`.
  - `test_install_symlinked_rc_untouched`: `~/.zshrc` a symlink; target content unchanged, output contains `skip` and the line.
- [ ] **Step 2: Run, expect FAIL.**
- [ ] **Step 3: Implement** `qlog` and `install.sh` (`#!/usr/bin/env bash`, `set -euo pipefail`, executable).
- [ ] **Step 4: Run tests, expect all PASS;** `shellcheck zoox-notebook/scripts/qlog zoox-notebook/scripts/install.sh zoox-notebook/scripts/copy_to_gdrive.sh` clean.
- [ ] **Step 5: Commit** in `zoox-notebook`: `git commit -m "Add qlog and installer"`.

### Task 7: copy_to_gdrive.sh and Obsidian config

**Files:**
- Modify: `zoox-notebook/scripts/copy_to_gdrive.sh`
- Create: `zoox-notebook/templates/daily.md`, `.obsidian/daily-notes.json`, `.obsidian/templates.json`, `.obsidian/community-plugins.json`, `.obsidian/plugins/{obsidian-tasks-plugin,dataview,templater-obsidian,terminal}/`

- [ ] **Step 1:** Update `copy_to_gdrive.sh`: drop org conversion; resolve repo root from its own path; combine `journal/**/*.md` in date order (sorted paths) into `combined_journal.md`; copy to the existing `DRIVE_DIR`. Keep the tool `fd`-free and `find`-free (use a bash glob with `globstar`, or `git ls-files journal`).
- [ ] **Step 2:** `templates/daily.md` with sections `## Focus`, `## Log`, `## Open Loops`, each followed by an empty `- ` bullet.
- [ ] **Step 3:** `.obsidian/daily-notes.json`: `{"folder": "zoox-notebook/journal", "format": "YYYY/MM-MMMM/YYYY-MM-DD", "template": "zoox-notebook/templates/daily"}`. `.obsidian/templates.json`: `{"folder": "zoox-notebook/templates"}`.
- [ ] **Step 4:** Copy the four plugin folders (including `data.json` where present) and `community-plugins.json` from `~/projects/journal/.obsidian/`.
- [ ] **Step 5: Verify**

Run: `for f in .obsidian/*.json; do python3 -m json.tool "$f" >/dev/null || echo BAD $f; done; shellcheck zoox-notebook/scripts/copy_to_gdrive.sh`
Expected: no output. Then ask Mike to open the vault in Obsidian, press the daily-note hotkey, and confirm `zoox-notebook/journal/2026/10-October/2026-10-20.md` opens with the template (or existing migrated content) and Tasks queries render.

Run: `DRIVE_DIR=$(mktemp -d) bash zoox-notebook/scripts/copy_to_gdrive.sh` (make `DRIVE_DIR` overridable by env)
Expected: `combined_journal.md` exists and starts with the earliest 2022 day.

- [ ] **Step 6: Commit** in `zoox-notebook` (script, template) and root (`.obsidian`).

### Task 8: index.md, log.md, CLAUDE.md in both repos

**Files:**
- Create: `zoox-notebook/{CLAUDE.md,index.md,log.md}`, `mike-notes/{CLAUDE.md,index.md,log.md}`

- [ ] **Step 1: Decision gate.** `mike-notes/claude.md` (a note) collides with `CLAUDE.md` on macOS's case-insensitive filesystem, and Claude Code would load it as instructions. Ask Mike: rename the note to `claude-code.md` (recommended, updating any `[[claude]]` links) or put the rules in `AGENTS.md` instead.
- [ ] **Step 2:** `zoox-notebook/CLAUDE.md`, standalone: layout and where new things go; index/log upkeep on every add, move, or substantial change; wikilinks and frontmatter; unique names for topic notes; never write into `journal/` day files unless asked (reading is fine); git rule: after each change `git pull --rebase`, commit, `git push`; on conflict stop and tell Mike, never force-push; `qlog` usage and `scripts/install.sh`.
- [ ] **Step 3:** `mike-notes/CLAUDE.md`: same structure minus journal, qlog, and push-immediately rule (commit only; Mike pushes), plus "no Zoox content added here".
- [ ] **Step 4:** `index.md` in each: one line per note or project as `- [[name]]: short description`, grouped by top-level folder; journal linked by year only. Descriptions come from reading each note; no invented facts.
- [ ] **Step 5:** `log.md` in each: header, then `- 2026-10-20: ...` lines describing this setup, newest first.
- [ ] **Step 6: Verify**

Run: `rg -o '\[\[([^\]|#]+)' -r '$1' zoox-notebook/index.md mike-notes/index.md | sort -u` and check each resolves with `fd`.
Expected: all resolve. `rg -n '—' zoox-notebook/*.md mike-notes/*.md CLAUDE.md` prints nothing.

- [ ] **Step 7: Commit** in each repo.

### Task 9: Final review and push

- [ ] **Step 1:** Show Mike `git log --stat` since start for `zoox-notebook` and `mike-notes`, and the root log.
- [ ] **Step 2: Gate.** On approval, `git -C zoox-notebook push` and `git -C mike-notes push`. Root repo stays local.
