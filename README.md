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

Clone the repository, then link each skill folder into the agent's skills folder.

```sh
ln -sfn $(pwd)/skills/code-docs ~/.claude/skills/code-docs
ln -sfn $(pwd)/skills/inc-x ~/.claude/skills/inc-x
ln -sfn $(pwd)/skills/testcraft ~/.claude/skills/testcraft
ln -sfn $(pwd)/skills/cpp ~/.claude/skills/cpp

ln -sfn $(pwd)/skills/code-docs ~/.codex/skills/code-docs
ln -sfn $(pwd)/skills/inc-x ~/.codex/skills/inc-x
ln -sfn $(pwd)/skills/testcraft ~/.codex/skills/testcraft
ln -sfn $(pwd)/skills/cpp ~/.codex/skills/cpp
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
