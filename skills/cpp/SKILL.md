---
name: cpp
description: C++ code style, build and documentation rules. Use whenever writing,
  editing or reviewing C++ code or xmake files.
---

# C++ guidelines

## Build

**The xmake rules and tasks come from toolchest.** `xmake/*.lua`, `.clang-format`,
`.clang-tidy` and `.clangd` are copied into each project by toolchest's `sync.py`.
If a project lacks `xmake/*.lua`, ask the user to sync it before using the commands
below; do not write these files yourself. Do not edit them in the project: changes
go into toolchest.

**Configure with `xmake preset dev|tsan|fuzz|release`** not with `xmake f --flag`.
A preset pins every option, a bare flag leaves the rest at whatever was set
before. If you change the configuration, restore what you found in the same turn.

**Always use `xmake`**, `xmake test`, `xmake run <target>`, `xmake coverage`.
Never execute a binary under `build/` directly and never call the compiler by hand,
that bypasses the environment set up and leaves artifacts like `default.profraw`
in the project root.

**Name test targets `*_test` and benchmarks `*_bench`**, the `test` and `bench` rules
add GoogleTest or Google Benchmark and the rest of the setup. A target lists only its
files and dependencies.

## Code style

**Always brace control statements** Every `if`, `else`, `for`, `while`, and
`do` body gets `{}` — even a single-line body.

**Template type parameters** are declared with `typename`, not `class`, and their
names end with `T`: `typename ValueT`, not `typename Value`. A single `T` is fine.

**Data first, behavior second** Usually object is a class with the private data
in the beginning, then public constants, fields, constructors, and methods.

**Don't split implementation across the header and a `.cpp`** For any
given class or struct, put *all* its function bodies in one place: either fully
inline in the header, or all out-of-line in the matching `.cpp`.

**Prefer a reference parameter** Take a pointer only when a reference can't do the job, and state its contract in the `///` comment.

**Return results, not out-parameters** When the call can fail, return `std::optional` or `std::expected`. Use an out-parameter only to reuse the caller's storage.

**Use propper include style** according Google Style selected in `.clang-tidy`:
First include - corresponding to current `.cpp` in `""`, blank line.
Dependencies in `<>`, blank line. Standard dependencies use `<>`, blank line.
The last is files from the current repo in `""`.

## Check and format with clangd

Never call `clang-tidy` or `clang-format`. Use `clangd.py` from this skill's directory on every file you change:

- `python3 clangd.py format <files>` formats in place.
- `python3 clangd.py check <files>` prints diagnostics. Exit 0 means clean, 1 means findings, 2 means the check failed. Add `-v` when a check name alone doesn't tell you what to fix.

## Documentation

Use `///` and Doxygen tags like `@return`, `@ref`, `@arg`, and so on for documentation.
