---
name: test
description: Write or review automated tests that read as a specification and keep code and test reports low-noise, using table-driven tests and coverage. Use whenever writing new tests, adding test cases, modifying or fixing existing tests, or reviewing test code, in any language or framework.
---

# Test Writing Instruction Set

## Objective

AI makes tests cheap to write. Suites grow to thousands of tests, test reports grow
with them, and a human can no longer follow what is tested or judge whether the tests
are any good. These rules optimize for the quality of tests and low noise, in the test
code and in the test report, not for the number of tests.

## Scope

These rules apply to any language and test framework. Apply each rule with the
language's idiomatic tools. Examples are given for C++, Rust, Go, and Python; in other
languages, use the closest equivalent.

### Project Conventions Win

If these rules contradict the project's documented test conventions, follow the
project. Warn the user about the contradiction and ask for a decision or action.

## Workflow

When writing tests:

1. Read the project's test conventions and existing tests (see Project Conventions
   Win). Find the coverage command; if there is none, suggest one (see Coverage).
2. List the flows of the code under test: positive, negative, boundaries (see What to
   Test).
3. Write the cases as tables (see Table-Driven Tests) with assertions that produce a
   useful failure report (see Assertions).
4. Run the tests with coverage. Add cases for untested flows; remove cases that add
   no coverage, except boundaries.
5. Report the result (see Output Format).

When reviewing tests, go through the Checklist and report as in Output Format.

## What to Test

The test cases of a function or class are its specification. A reader should learn
what the code does from its tests.

- **Positive cases**: valid input and the expected result.
- **Negative cases**: invalid input, errors, rejected states.
- **One case per flow**: each case exercises a distinct flow through the code. Inputs
  that take the same flow are one case, not forty.
- **Boundaries**: always test them (empty, zero, maximum, just past the maximum), even
  when they take the same branch as another case. They are part of the specification
  and fix the behavior the code must follow.

## Coverage

Run tests with branch coverage (or the closest the tool supports) to see which flows
are untested and which cases add no new coverage. Coverage is a tool for choosing
cases, not a percentage target. A boundary case is kept even when it adds no coverage.

If the project has no coverage command, suggest setting one up to the user; never set
it up without asking. Once approved, add it as a runnable target (script, Makefile, or
similar) and one line in the project docs pointing to it.

| Language | Command |
| --- | --- |
| C++ | build with `--coverage`, then `gcovr`; or clang with `-fprofile-instr-generate -fcoverage-mapping`, then `llvm-cov report` |
| Rust | `cargo llvm-cov` |
| Go | `go test -coverprofile=cover.out ./...`, then `go tool cover -func=cover.out` |
| Python | `coverage run --branch -m unittest`, then `coverage report -m` (coverage.py) |

## Assertions

Judge each assertion by the report it produces when it fails: does the report show
what is needed to understand the failure? Keep assertion messages short, usually only
the case name.

- A comparing assertion (`EXPECT_EQ`, `assert_eq!`, testify `assert.Equal`,
  `self.assertEqual`) prints both values. Add no explanation to it.
- A boolean check is fine when the boolean is the behavior under test, such as
  `is_err()` or `has_value()`: the report points to the failed check.
- A helper that collapses values into a boolean hides them: `assert_true(equal_float(a,
  b, bias))` reports only `false`. Use a comparing assertion instead (`EXPECT_NEAR`,
  testify `assert.InDelta`, `self.assertAlmostEqual(a, b, delta=bias)`, an
  approx-style macro in Rust). If none
  exists, add a message with the values.

Language notes:

- **Go**: use testify. Put the expected value first: `assert.Equal(t, want, got)`. Use
  `assert` inside case loops so the other cases still run; use `require` only when
  continuing makes no sense. If the project does not use testify, suggest adding it to
  the user and meanwhile use `t.Errorf` in the form `F(input) = got, want want`.
- **Python**: with unittest, use the `self.assert*` methods. A bare `assert` prints no
  values when it fails. Under pytest a bare `assert` is fine, pytest rewrites it to
  show the values.

## Table-Driven Tests

Write cases as a table inside one plain test function. Do not use framework
parameterization machinery (GoogleTest `TEST_P` / `INSTANTIATE_TEST_SUITE_P`, `rstest`,
`pytest.mark.parametrize`): it adds noise in the code, in execution, and in test names,
and grows the report by one line per case.

The default form is the reversed table: a `check` helper first, then one call per
case. Go is the exception and uses the plain table, which is the standard Go style.

One table holds only cases that share the same logic. Cases that need different setup
or different checks go in a separate table or a plain test.

### Naming

- The test function has a short name for the set of cases, such as `parse`.
- Each case has a `name`, the first parameter of `check` or the first field of a Go
  case struct. It carries the context of the case, such as `"negative"` or
  `"above max"`.

A green run shows only the test name. A failure shows the test name, the case name,
and the assertion report. Do not encode the case in long test function names such as
`returns_empty_list_when_no_orders_match`.

### Identifying the Failing Case

Every failure must name its case. Name it once, at the start of `check`, so every
assertion in it is covered:

| Language | Start of `check` |
| --- | --- |
| C++ | `SCOPED_TRACE(name);` with `EXPECT_*` |
| Rust | `scoped_trace!("{name}");` from the `scoped_trace` crate (see below) |
| Python | `with self.subTest(name):` (unittest) or `with subtests.test(name):` (pytest 9 or later, earlier with the `pytest-subtests` plugin) |
| Go | `t.Run(tc.name, ...)` around the case |

**Rust**: add the crate as a dev-dependency. It prints the name when a panic leaves
`check`, like `SCOPED_TRACE`.

```toml
[dev-dependencies]
scoped_trace = { git = "https://github.com/chocolacula/scoped_trace" }
```

If none of these is available, use the project's existing named-case helper. As a
last resort, put the case name in each assertion message and suggest a shared helper
to the user. Never create one without asking.

### Reversed Table

Declare the logic first as a local helper or lambda named `check`, taking `name`
first, then call it once per case. The parameter names label the columns, so no case
struct is needed.

```cpp
TEST(ParsePercent, Parse) {
  auto check = [](std::string_view name, std::string_view input, int want) {
    SCOPED_TRACE(name);
    EXPECT_EQ(parse_percent(input), want);
  };
  check("zero",    "0",   0);
  check("max",     "100", 100);
  check("typical", "42",  42);
}
```

```rust
use scoped_trace::scoped_trace;

#[test]
fn parse() {
    let check = |name: &str, input: &str, want: u32| {
        scoped_trace!("{name}");
        assert_eq!(parse_percent(input), want);
    };
    check("zero",    "0",   0);
    check("max",     "100", 100);
    check("typical", "42",  42);
}
```

```python
class ParsePercentTest(unittest.TestCase):
    def test_parse(self):
        def check(name, input, want):
            with self.subTest(name):
                self.assertEqual(want, parse_percent(input))

        check("zero",    "0",   0)
        check("max",     "100", 100)
        check("typical", "42",  42)
```

### Table (Go)

Declare the cases first, then a `for` loop with the logic once: calls and assertions.

```go
func TestParse(t *testing.T) {
    cases := []struct {
        name  string
        input string
        want  int
    }{
        {"zero", "0", 0},
        {"max", "100", 100},
        {"typical", "42", 42},
    }
    for _, tc := range cases {
        t.Run(tc.name, func(t *testing.T) {
            assert.Equal(t, tc.want, ParsePercent(tc.input))
        })
    }
}
```

---

## Checklist

Summary only, the sections above are the full rules.

- [ ] Does it follow the **project's test conventions**, with contradictions raised to
  the user?
- [ ] Do the cases read as a **specification**: positive, negative, boundaries?
- [ ] Is there **one case per flow**, with no repeats of the same flow?
- [ ] Was **coverage** checked for untested flows and redundant cases?
- [ ] Are cases written as **tables** in plain test functions, without
  parameterization machinery, as a reversed table outside Go?
- [ ] Does one table hold only cases with the **same logic**?
- [ ] Is the test name **short**, and does each case have a `name` first?
- [ ] Does every failure **name its case**?
- [ ] Does every assertion produce a **useful failure report**, with short messages?

---

## Output Format

**When writing tests:** produce tests that follow the rules above, run them with
coverage, and report which flows are covered and which are deliberately left out.

**When reviewing tests:** list each violation with its location, the rule it breaks,
and a suggested rewrite.
