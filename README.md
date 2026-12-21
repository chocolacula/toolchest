<p align="center">
  <img src="logo.png" alt="logo" width="500"/>
</p>

A set of useful tools, instructions, skills and configuration files that I share across my projects
to improve the quality of code and life.

## Install

### General AI rules

Add links for your agent

```sh
code ~/.claude/CLAUDE.md
code ~/.codex/AGENTS.md
```

### Skills

For Claude Code, the repository is a local plugin marketplace named `toolchest` with one
plugin, `tc`. Its skills load as `tc:doc`, `tc:test`, `tc:inc` and `tc:cpp`, so they never
collide with other skills. Clone the repository, then run in Claude Code with the full path
to the clone:

```txt
/plugin marketplace add /path/to/toolchest
/plugin install tc@toolchest
```

Claude Code loads the skills from the clone itself, so an edited skill takes effect in the
next session.

For Codex, link each skill folder into its skills folder.

```sh
mkdir -p ~/.codex/skills
for s in doc test inc cpp; do ln -sfn $(pwd)/skills/$s ~/.codex/skills/$s; done
```

### Syncing files into projects

`sync.py` copies files from this repository into other repositories, such as `cpp/` configs
and xmake plugins. Each section of `sync.toml` maps `files` (paths or globs relative to this
repository) to the `to` directories they are copied into. Run the script after every change.

```sh
cp sync.example.toml sync.toml
./sync.py
```

Edit the files only here. A copy with uncommitted changes is skipped, not overwritten.
Copy `cpp/.vscode` by hand, it needs per-project changes.
