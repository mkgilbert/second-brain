# second-brain

My Obsidian vault. One vault, three git repos:

```
second-brain/          # this repo (personal): vault config, Claude command, docs
├── .obsidian/         # Obsidian settings and community plugins, tracked here
├── .claude/commands/  # /import-notes
├── docs/              # design docs and plans for the vault itself
├── import/            # quick notes from Hyper+J, gitignored, waiting to be filed
├── mike-notes/        # nested repo (personal GitHub): knowledge that stays with me
└── zoox-notebook/     # nested repo (company git): everything for the current job
```

The nested repos are ignored by this repo's `.gitignore`. Each keeps its own remote and history. The rule: company content lives only in the company notebook, never here or in `mike-notes`.

## Daily use

- **Journal.** In Obsidian, click "Open today's daily note" (calendar icon). It creates `<notebook>/journal/YYYY/MM-MMMM/YYYY-MM-DD.md` from the template: Focus, To Do (live list of open tasks), Log, Done (live list of tasks finished that day), Open Loops (waiting on, blockers).
- **Tasks.** Write `- [ ] #todo ...` anywhere in a daily note. Check them off by clicking the box in Live Preview or with "Tasks: Toggle task done", so the `✅ date` gets added. Typing `x` by hand skips it and the task never shows under Done.
- **Sync.** Obsidian Git commits and pushes the notebook every 5 minutes and pulls every 10. `mike-notes` and this repo are committed and pushed by hand.
- **Quick notes.** `Hyper+J` anywhere opens a floating box. `Cmd+Enter` saves to `import/`, `Esc` cancels. Later, run `/import-notes` in Claude Code from the vault root: it shows a plan for where each note goes, waits for approval, then files and commits. `import/` is not backed up, so file it often.
- **Other machines.** Clone only the notebook, run `scripts/install.sh` once, then `qlog "message"` appends to `scratchpads/<host>.md` and pushes.

## Set up on a new laptop

1. Install [Obsidian](https://obsidian.md), [Claude Code](https://claude.ai/code), Hammerspoon, git, `rg`, `fd`.
2. Dotfiles (includes the Hammerspoon config with the `Hyper+J` box):
   ```
   git clone git@github.com:mkgilbert/env_setup.git ~/projects/env_setup
   cd ~/projects/env_setup && ./setup.sh macos
   ```
   `setup.sh` links everything in `macos/hammerspoon/` into `~/.hammerspoon/`. Start Hammerspoon, grant it Accessibility, Reload Config. The box saves to `~/projects/second-brain/import/`, so keep the vault at that path or change `IMPORT_DIR` in `quicknote.lua`.
3. The vault and its two nested repos:
   ```
   git clone <this repo> ~/projects/second-brain
   cd ~/projects/second-brain
   git clone git@github.com:mkgilbert/notes.git mike-notes
   git clone <company notebook repo> zoox-notebook
   ```
4. Open `~/projects/second-brain` in Obsidian as a vault ("Open folder as vault").
5. **Settings → Community plugins → Turn on community plugins** (trust the vault). New vaults start in Restricted mode and no plugin runs until you do this. Check that Tasks, Git, Dataview, Templater, and Terminal are all on, then quit and reopen Obsidian (`Cmd+Q`).
6. Check: open today's daily note; the To Do block should render as a task list (in Live Preview, not Source mode). Within 5 minutes Obsidian Git should commit it.
7. qlog on the laptop: `<notebook>/scripts/install.sh`.
8. Optional, for the in-Obsidian terminal ("Terminal: Open terminal", Integrated profile): `python3 -m pip install psutil`, and set the profile's Python to its full path, since Obsidian launched from the Dock does not see your shell `PATH`.

## Set up at a new company

The vault, this repo, `mike-notes`, `env_setup`, and the Hammerspoon box all move with me. The company notebook does not: it belongs to the company and stays on its git server.

### Before leaving the old job

- Make sure `import/` is empty (run `/import-notes`) and nothing personal is stuck in the notebook.
- The notebook's generic tooling (`scripts/qlog`, `scripts/install.sh`, `scripts/tests/`, `templates/daily.md`, the structure of its `CLAUDE.md`) was written for the notebook and lives in the company repo. Whether you can take a copy is a company policy question. If not, the pieces below are enough to rebuild them.
- Remove the old notebook folder from the vault: `rm -rf ~/projects/second-brain/zoox-notebook`.

### Create the new notebook

1. Create an empty repo on the new company's git server, for example `notes`. Clone it into the vault as `<company>-notebook`.
2. Create the layout:
   ```
   journal/  projects/  knowledge/  incidents/  meetings/  people/
   scratchpads/  templates/  scripts/  images/
   index.md  log.md  CLAUDE.md
   ```
3. `templates/daily.md`:
   ````markdown
   # {{date:dddd, MMMM D, YYYY}}

   ## Focus
   - 

   ## To Do
   ```tasks
   not done
   (due on or before {{query.file.filenameWithoutExtension}}) OR (scheduled on or before {{query.file.filenameWithoutExtension}})
   sort by priority
   sort by due
   ```

   ## Log
   - 

   ### Done
   ```tasks
   done on {{query.file.filenameWithoutExtension}}
   ```

   ## Open Loops
   - 
   ````
4. `CLAUDE.md` should cover: what the repo is and that it must work cloned on its own; the layout and where new things go; the journal is written by hand and Claude only writes to it through `/import-notes` after approval; Tasks syntax; wikilinks, frontmatter, never invent facts (`status: draft`), plain punctuation; keep `index.md` and `log.md` current; git is pull --rebase, commit, push right away, stop on conflict, never force-push; qlog.
5. `scripts/qlog`: append `### YYYY-MM-DD HH:MM` and the message to `scratchpads/<hostname -s>.md`, then pull --rebase --autostash, commit only that file, push. Stop without logging if the pull hits a conflict. `scripts/install.sh`: symlink every executable in `scripts/` into `~/.local/bin`, and add `~/.local/bin` to `PATH` in `~/.zshrc` and `~/.bashrc` if missing (skip rc files that are symlinks and print the line instead).

### Point the vault at the new notebook

Replace `zoox-notebook` with the new folder name in each of these:

| File | Setting |
|---|---|
| `.gitignore` | the ignored nested repo |
| `.obsidian/daily-notes.json` | `folder`, `template` |
| `.obsidian/templates.json` | `folder` |
| `.obsidian/plugins/obsidian-git/data.json` | `basePath` |
| `.obsidian/plugins/obsidian-tasks-plugin/data.json` | `filenameAsDateFolders` |
| `.claude/commands/import-notes.md` | every path and the company name |
| `CLAUDE.md` | layout, IP boundary, daily notes |

`rg -l zoox --glob '!*/main.js'` from the vault root finds anything missed. Restart Obsidian afterward. `docs/` is the history of how the vault was built and can stay as is.

## Gotchas

- A Tasks block showing as plain code means community plugins are off (Restricted mode) or the note is in Source mode.
- Notes created before a template change keep the old layout. Paste the new sections in by hand.
- Two notes with the same name make `[[name]]` ambiguous. Link by path instead: `[[projects/x/design|design]]`.
- Obsidian Git only handles the notebook (`basePath`). Commit this repo and `mike-notes` yourself.
