#!/usr/bin/env python3
"""Copies toolchest files into other repositories, as mapped in sync.toml.

Each section of sync.toml copies its `files` into every directory in `to`.
`files` are paths or globs relative to toolchest; files ignored by toolchest's
git are left out. A file keeps its path below the part of its pattern before
the first wildcard, or below its directory for a plain path. A target must be
inside an existing git work tree; missing directories inside it are created.

A target file with uncommitted changes is never overwritten, so an edit made
there can be moved into toolchest first.
"""

import shutil
import subprocess
import sys
import tomllib
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / "sync.toml"
WILDCARDS = set("*?[")


def git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(cwd), *args], capture_output=True, text=True
    )


def expand(pattern: str) -> list[tuple[Path, PurePosixPath]]:
    """Returns (source, path inside the target) for every file the pattern matches."""
    parts = PurePosixPath(pattern).parts
    if PurePosixPath(pattern).is_absolute() or ".." in parts:
        raise SystemExit(f"{pattern!r}: paths must stay inside toolchest")
    fixed = 0
    while fixed < len(parts) and not WILDCARDS & set(parts[fixed]):
        fixed += 1
    base = ROOT.joinpath(*parts[: fixed if fixed < len(parts) else -1])

    files = sorted(p for p in ROOT.glob(pattern) if p.is_file())
    if files:
        ignored = git(ROOT, "check-ignore", "--", *map(str, files)).stdout.splitlines()
        files = [p for p in files if str(p) not in ignored]
    if not files:
        raise SystemExit(f"{pattern!r} matches no files in {ROOT}")
    return [(p, PurePosixPath(p.relative_to(base).as_posix())) for p in files]


def load_config() -> dict[Path, dict[PurePosixPath, Path]]:
    """Returns, for each target directory, its files keyed by their path inside it."""
    if not CONFIG.exists():
        raise SystemExit(f"{CONFIG} not found, start from sync.example.toml")
    with CONFIG.open("rb") as f:
        config = tomllib.load(f)

    targets: dict[Path, dict[PurePosixPath, Path]] = {}
    for name, section in config.items():
        if not isinstance(section, dict) or section.keys() != {"files", "to"}:
            raise SystemExit(f"[{name}] must have exactly `files` and `to`")
        files = [item for pattern in section["files"] for item in expand(pattern)]
        for target in section["to"]:
            mapped = targets.setdefault(Path(target).expanduser().resolve(), {})
            for src, rel in files:
                if mapped.setdefault(rel, src) != src:
                    raise SystemExit(
                        f"{target}/{rel} comes from both {mapped[rel]} and {src}"
                    )
    return targets


def has_uncommitted_changes(file: Path) -> bool:
    result = git(file.parent, "status", "--porcelain", "--", file.name)
    if result.returncode != 0:
        raise SystemExit(f"git status failed in {file.parent}: {result.stderr}")
    return bool(result.stdout.strip())


def sync_dir(target: Path, files: dict[PurePosixPath, Path]) -> bool:
    """Returns False if the directory or any file was skipped."""
    print(target)
    # Checked from the nearest existing directory, so a misspelled repository
    # name fails instead of creating directories outside any repository.
    existing = next(p for p in (target, *target.parents) if p.is_dir())
    if git(existing, "rev-parse", "--is-inside-work-tree").stdout.strip() != "true":
        print("  error: not in a git repository")
        return False

    ok = True
    changed = False
    for rel, src in sorted(files.items()):
        dst = target / rel
        if dst.exists() and dst.read_bytes() == src.read_bytes():
            continue
        if dst.exists() and has_uncommitted_changes(dst):
            print(
                f"  skipped {rel}: uncommitted changes, move them into toolchest first"
            )
            ok = False
            continue
        action = "updated" if dst.exists() else "added"
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        print(f"  {action} {rel}")
        changed = True

    if ok and not changed:
        print("  up to date")
    return ok


def main() -> int:
    results = [sync_dir(target, files) for target, files in load_config().items()]
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
