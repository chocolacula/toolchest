#!/usr/bin/env python3
"""Check or format C and C++ files with clangd, the way an editor does.

    clangd.py check [-v] FILE...  print diagnostics grouped by file, clang-tidy
                                  findings by check name only, -v for full messages
    clangd.py format FILE...      format in place, print the files that changed

Exit status: 0 clean, 1 check printed diagnostics, 2 clangd failed.
The tool is used by AI agents and save tokens by optimizing output length.
"""

import itertools
import json
import os
import queue
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from typing import IO, Any
from urllib.parse import unquote, urlparse

# Seconds to wait for any message from clangd before giving up.
TIMEOUT = 120
SEVERITY = {1: "error", 2: "warning", 3: "info", 4: "hint"}


class ClangdError(Exception):
    pass


def find_clangd() -> str:
    if shutil.which("xcrun"):
        found = subprocess.run(
            ["xcrun", "--find", "clangd"], capture_output=True, text=True
        )
        if found.returncode == 0:
            return found.stdout.strip()
    path = shutil.which("clangd")
    if not path:
        raise ClangdError("clangd not found")
    return path


def has_compile_database(path: Path) -> bool:
    """Tells whether clangd will find compile flags for `path` instead of guessing them."""
    return any(
        (folder / sub / name).is_file()
        for folder in path.parents
        for sub in (".", "build")
        for name in ("compile_commands.json", "compile_flags.txt")
    )


class Clangd:
    """A clangd process that lives for the duration of a `with` block."""

    def __enter__(self) -> "Clangd":
        self._proc = subprocess.Popen(
            [find_clangd(), "--background-index=false", "--log=error"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
        )
        assert self._proc.stdin and self._proc.stdout  # Always set with PIPE.
        self._stdin: IO[bytes] = self._proc.stdin
        self._stdout: IO[bytes] = self._proc.stdout
        self._inbox: queue.Queue = queue.Queue()
        self._next_id = 0
        self._diagnostics: dict[str, list] = {}
        threading.Thread(target=self._read, daemon=True).start()
        result = self._request(
            "initialize",
            {
                "processId": None,
                "rootUri": None,
                "capabilities": {
                    "general": {"positionEncodings": ["utf-8"]},
                    "offsetEncoding": ["utf-8"],
                    "textDocument": {
                        "publishDiagnostics": {"relatedInformation": True}
                    },
                },
            },
        )
        encoding = result.get("offsetEncoding") or result["capabilities"].get(
            "positionEncoding", "utf-16"
        )
        if encoding != "utf-8":
            raise ClangdError(f"clangd uses {encoding} positions, utf-8 is required")
        self._notify("initialized", {})
        return self

    def __exit__(self, exc_type, *_) -> None:
        try:
            if exc_type is None:
                self._request("shutdown", None)
                self._notify("exit", None)
                self._proc.wait(timeout=10)
        finally:
            if self._proc.poll() is None:
                self._proc.kill()

    def diagnostics(self, path: Path) -> list[dict]:
        key = unquote(self._open(path))
        self._wait(lambda _: key in self._diagnostics)
        return self._diagnostics[key]

    def format(self, path: Path) -> list[dict]:
        uri = self._open(path)
        options = {
            "tabSize": 2,
            "insertSpaces": True,
        }  # Required by LSP, clangd follows .clang-format.
        return (
            self._request(
                "textDocument/formatting",
                {"textDocument": {"uri": uri}, "options": options},
            )
            or []
        )

    def _open(self, path: Path) -> str:
        uri = path.as_uri()
        text = (
            path.read_bytes().decode()
        )  # Not read_text: positions must match the bytes on disk.
        self._notify(
            "textDocument/didOpen",
            {
                "textDocument": {
                    "uri": uri,
                    "languageId": "cpp",
                    "version": 1,
                    "text": text,
                }
            },
        )
        return uri

    def _request(self, method: str, params) -> Any:
        self._next_id += 1
        id_ = self._next_id
        self._send({"jsonrpc": "2.0", "id": id_, "method": method, "params": params})
        reply = self._wait(lambda m: m.get("id") == id_ and "method" not in m)
        if "error" in reply:
            raise ClangdError(f"{method}: {reply['error']['message']}")
        return reply["result"]

    def _notify(self, method: str, params) -> None:
        self._send({"jsonrpc": "2.0", "method": method, "params": params})

    def _send(self, message: dict) -> None:
        body = json.dumps(message).encode()
        self._stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
        self._stdin.flush()

    def _wait(self, done) -> dict:
        """Handles messages from clangd until `done(message)` is true and returns that message."""
        while True:
            try:
                message = self._inbox.get(timeout=TIMEOUT)
            except queue.Empty:
                raise ClangdError("clangd timed out") from None
            if message is None:
                raise ClangdError("clangd exited")
            if message.get("method") == "textDocument/publishDiagnostics":
                params = message["params"]
                self._diagnostics[unquote(params["uri"])] = params["diagnostics"]
            elif (
                "id" in message and "method" in message
            ):  # A request from clangd, answer it.
                self._send({"jsonrpc": "2.0", "id": message["id"], "result": None})
            if done(message):
                return message

    def _read(self) -> None:
        out = self._stdout
        while True:
            length = None
            while line := out.readline().strip():
                name, _, value = line.partition(b":")
                if name.lower() == b"content-length":
                    length = int(value)
            if length is None:  # clangd closed its output.
                self._inbox.put(None)
                return
            self._inbox.put(json.loads(out.read(length)))


def apply_edits(data: bytes, edits: list[dict]) -> bytes:
    """Applies LSP text edits whose positions count UTF-8 bytes."""
    starts = list(
        itertools.accumulate((len(line) + 1 for line in data.split(b"\n")), initial=0)
    )

    def offset(position: dict) -> int:
        return min(starts[position["line"]] + position["character"], len(data))

    for edit in sorted(edits, key=lambda e: offset(e["range"]["start"]), reverse=True):
        start, end = offset(edit["range"]["start"]), offset(edit["range"]["end"])
        data = data[:start] + edit["newText"].encode() + data[end:]
    return data


def position(range_: dict) -> str:
    start = range_["start"]
    return f"{start['line'] + 1}:{start['character'] + 1}"


def print_diagnostics(
    name: str, path: Path, diagnostics: list[dict], verbose: bool
) -> None:
    """Prints one file's diagnostics under its name.

    Without `verbose`, clang-tidy findings show only the check name.
    """
    print(name)
    for diagnostic in sorted(
        diagnostics,
        key=lambda d: (d["range"]["start"]["line"], d["range"]["start"]["character"]),
    ):
        brief = not verbose and diagnostic.get("source") == "clang-tidy"
        severity = SEVERITY.get(diagnostic.get("severity", 1), "error")
        code = f" [{diagnostic['code']}]" if "code" in diagnostic else ""
        message = diagnostic["message"].removesuffix(" (fix available)")
        text = "" if brief else f": {message}"
        print(f"  {position(diagnostic['range'])}: {severity}{text}{code}")
        if brief:
            continue
        for note in diagnostic.get("relatedInformation", []):
            where = note["location"]
            note_path = Path(unquote(urlparse(where["uri"]).path)).resolve()
            prefix = "" if note_path == path else f"{os.path.relpath(note_path)}:"
            print(f"    {prefix}{position(where['range'])}: note: {note['message']}")


def main(argv: list[str]) -> int:
    command, args = (argv[0], argv[1:]) if argv else ("", [])
    verbose = command == "check" and args[:1] == ["-v"]
    names = args[1:] if verbose else args
    if command not in ("check", "format") or not names:
        print(__doc__, file=sys.stderr)
        return 2
    found = False
    try:
        with Clangd() as clangd:
            for name in names:
                path = Path(name).resolve()
                if command == "check":
                    if not has_compile_database(path):
                        raise ClangdError(f"no compile_commands.json for {name}")
                    diagnostics = clangd.diagnostics(path)
                    if diagnostics:
                        found = True
                        print_diagnostics(name, path, diagnostics, verbose)
                else:
                    data = path.read_bytes()
                    formatted = apply_edits(data, clangd.format(path))
                    if formatted != data:
                        path.write_bytes(formatted)
                        print(name)
    except (ClangdError, OSError, UnicodeDecodeError) as error:
        print(f"clangd.py: {error}", file=sys.stderr)
        return 2
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
