# AGENTS.md

Personal Obsidian vault made of three independent git repos. Not a software project: no build, tests, linter, or package manager. "Verification" means reading files or opening Obsidian.

## Repos

| Path | Remote | Contents |
|---|---|---|
| `.` (root) | `github.com:mkgilbert/second-brain` | `.obsidian/` config, `docs/`, `.claude/commands/` |
| `zoox-notebook/` (not on this machine) | `git.zooxlabs.com:mgilbert/notes.git` | all Zoox work; must work cloned alone |
| `notes/` (= `mike-notes/`) | `github.com:mkgilbert/notes.git` | personal knowledge |

- The personal notes repo is documented as `mike-notes/` but is checked out here as `notes/` (same remote). Root `.gitignore` lists `/mike-notes/` and `/zoox-notebook/`, not `/notes/`, so `notes/` appears untracked in the root repo. Never stage it: the root history must not absorb an embedded repo with its own remote.
- Commit from inside the repo that owns the file. Root and `notes/`: commit, do not push (Mike pushes). `zoox-notebook`: `git pull --rebase`, commit, push immediately; stop and report on conflict; never force-push.
- Zoox content (internal systems, people, tickets, incidents) never goes in root or `notes/`. Some older `notes/` entries predate that rule; leave them.

## Workflows

- `/import-notes` (`.claude/commands/import-notes.md`) files `import/*.md` into `zoox-notebook` or `notes/`. It must always show a plan and wait for approval before writing. `import/` is gitignored and unbacked-up, so filing is the only backup; leave declined pieces in place.
- `/standup` is a shim that reads `zoox-notebook/.claude/commands/standup.md`; it does nothing useful without that repo.
- Daily notes are hand-written by Mike; do not edit them unless asked. Path `zoox-notebook/journal/YYYY/MM-MMMM/YYYY-MM-DD.md`, template `zoox-notebook/templates/daily.md`.

## Writing notes

- Wikilinks, not relative Markdown links: `[[Note Name]]`, `[[Note Name#Heading]]`.
- YAML frontmatter for metadata. Never invent facts; mark uncertain notes `status: draft`.
- Plain punctuation, no em dashes.
- Before renaming or moving a note, update every link to it (`rg '\[\[Old Name'`); Obsidian only rewrites links when the rename happens in the app.
- Duplicate filenames make `[[name]]` ambiguous; link by path: `[[projects/x/design|design]]`.
- `.canvas` and `.base` files are valid vault content; edit as JSON/YAML.
- In `notes/`, the Claude Code note is `claude-code.md`, not `claude.md`, to avoid colliding with `CLAUDE.md` on case-insensitive filesystems.

## Notes repo upkeep

- On every add, move, rename, or substantial edit: update `index.md` (one line per note under its folder heading) and prepend a dated line to `log.md` (`- YYYY-MM-DD: what changed, with [[links]]`).
- Filing rules live in `notes/README.md` (where a new tidbit goes) and `notes/CLAUDE.md`; follow them instead of inventing a layout.

## Obsidian config is live, not decoration

- `.obsidian/` is tracked and controls behavior. These four still point at `zoox-notebook`:
  - `daily-notes.json`: `folder`, `template`
  - `templates.json`: `folder`
  - `plugins/obsidian-git/data.json`: `basePath`
  - `plugins/obsidian-tasks-plugin/data.json`: `filenameAsDateFolders`
- Plugin `main.js` / `styles.css` under `.obsidian/plugins/` are vendored releases, tracked on purpose. Do not "clean them up".
- Pointing the vault at a different notebook means editing those four plus `.gitignore`, `.claude/commands/import-notes.md`, and `CLAUDE.md`. `rg -l zoox --glob '!*/main.js'` finds strays. Restart Obsidian afterward.

Deeper rules: `CLAUDE.md` (vault-wide), `notes/CLAUDE.md` (personal notes), `docs/2026-10-20-obsidian-vault-setup-design.md` (why the layout is this way).
