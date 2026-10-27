# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working in this vault.

## What this is

A personal "second brain": one Obsidian vault made of three git repos. It is a notes vault, not a software project.

```
second-brain/          # root repo (personal, local for now): vault config, docs
├── .obsidian/         # vault config, tracked here
├── docs/              # design docs and plans for the vault itself
├── import/            # quick notes from the Hyper+J box, gitignored, waiting to be filed
├── mike-notes/        # nested repo, github.com:mkgilbert/notes.git, personal knowledge
└── zoox-notebook/     # nested repo, git.zooxlabs.com:mgilbert/notes.git, all Zoox work
```

The root `.gitignore` excludes both nested repos. Each keeps its own remote and history.

## IP boundary

- Zoox content (journal, projects, internal systems, people) goes only in `zoox-notebook/`.
- Nothing Zoox-specific goes in the root repo or in new `mike-notes/` notes.
- Work machines clone only `zoox-notebook`, so it must work on its own.

## Nested repo rules

Each nested repo has its own `CLAUDE.md`. When working inside one, follow it, including its git rules. Each also has an `index.md` and `log.md` to keep current.

## Conventions

- Link notes with Obsidian wikilinks (`[[Note Name]]`, `[[Note Name#Heading]]`), not relative Markdown links.
- Put metadata in YAML frontmatter properties. Tags can go in frontmatter or inline as `#tag`.
- Never invent facts. If unsure, add `status: draft`.
- Use plain punctuation, no em dashes.
- Before renaming or moving a note, update every wikilink that points to it (`rg '\[\[Old Name'`). Obsidian only rewrites links when the rename happens in the app.
- `.canvas` and `.base` files are valid vault content. Edit them as JSON/YAML.

## Daily notes

Daily notes live at `zoox-notebook/journal/YYYY/MM-MMMM/YYYY-MM-DD.md`, created from `zoox-notebook/templates/daily.md` (see `.obsidian/daily-notes.json`). Mike writes them by hand. Do not write into them unless asked.

## Quick notes (import/)

Mike captures rough notes with the Hyper+J Hammerspoon box (`env_setup/macos/hammerspoon/quicknote.lua`). Each lands in `import/YYYY-MM-DD HHMM.md`. `import/` is gitignored so Zoox content never enters the root repo.

`/import-notes` (`.claude/commands/import-notes.md`) files them into `zoox-notebook` or `mike-notes`. It always shows a plan and waits for Mike's approval before writing anything.
