---
name: doc
description: Write or review documentation in code and config files (docstrings, doc comments, module docs, config comments). Use whenever adding, editing, or reviewing any of these, including in passing while implementing something.
---

# Code Documentation Instruction Set

## Why

AI-written documentation tends to be noise: it restates the code, narrates how
the code works, and grows with every edit. Noise hides facts that matter
and makes the code harder to work with.

## Rules

The rules apply to all documentation, whether writing or reviewing.

### Rule 1: None by Default, Short When Needed

Before writing anything, ask: "Does this add information that isn't obvious from
the name and signature, without reading the body? Without it, would a reader make
a mistake or lose time?" If not, do not write it. Prefer making the code enforce a
constraint over documenting it.

When documentation is needed, keep it short. Its length follows what readers need
to know, not the amount of code: a config key or a simple adapter needs a line or
none. Long documentation is only for code whose users must understand how it
works to use it correctly, and whose code is too complex to read, such as heavily
optimized code that many people rely on. Importance alone does not justify
length. Shorten by leaving out facts, not grammar: write full sentences.

Do not shorten or remove documentation written by people that gives readers
details they need, even when it is too long. Documentation you wrote yourself gets no
such protection.

### Rule 2: No Implementation Details

Do not name:

- Specific data structures or implementations
- Libraries or frameworks, unless critical to usage
- Algorithms, unless they directly affect behavior
- Internal variables, callbacks, or files the reader cannot see

Describe what it does instead: the outcome, not the mechanism. Do not explain why
the design is correct. That belongs in design docs. Implementation details may go
in plain comments, not in documentation. Comments in config files count as
documentation.

### Rule 3: No External Coupling

Do not document:

- Which other components use this
- Specific use cases from other parts of the system
- Integration examples from your codebase
- Where a value came from
- Past or future versions (change history, planned changes)
- Your decisions or the conversation behind the code (tell the user instead)

Link only to files that are committed and stable in the repository. Never
reference ignored or generated files (such as AI plans, notes, or scratch files)
or work-in-progress plans and specs. Reference other documents (PDFs, external
specs) only if they are expected to outlive the code.

**Why:** Documentation goes stale when anything outside the current code changes.

### Rule 4: Stay Durable

Document what callers can rely on, not what the current implementation happens to
do. "Sorts in O(N²)" is a guarantee callers plan around. "Takes 2 ms" is a
measurement that changes with the next upgrade.

**Test by:** Imagining a different implementation with the same guarantees and
checking whether the documentation still applies.

### Rule 5: Be Consistent

For each function signature:

- Document every parameter or none.
- If you document the return value, also document what happens when there is
  nothing to return (error, exception, or empty result).

**Why:** Inconsistency signals hidden information and confuses users about what
they missed.

### Rule 6: Blank Line Before Each Doc Comment

Put a blank line before each doc comment, unless it is the first thing in its
block. Undocumented fields and declarations can stay next to each other.

```cpp
struct Connection {
  // Seconds before an idle connection is closed, or 0 for no timeout.
  int idle_timeout_;
  int retries_;
  int port_;

  // Must match the server's port.
  int peer_port_;
};
```

**Why:** Without blank lines, doc comments and declarations merge visually into
one block of text that is hard to read. Blank lines split it into logical blocks.

### Rule 7: American English, Plain Punctuation

Use American English wording. Avoid `--` and `;`. Use `-` and `,` respectively,
or split a sentence into two.

**Why:** One spelling and plain punctuation keep documentation consistent across
authors and easy to scan.

## Steps

### Step 1: Identify the Audience

Determine who will **use** this code: external consumers of an API or library,
team members integrating this component, or future maintainers extending it.
Write for them, not for yourself.

### Step 2: Write the One Sentence

State what the component is responsible for: the problem it solves or the
guarantee it provides. Skip it if the name already says so.

### Step 3: Add What a Reader Would Get Wrong

These are candidates, not a list to fill in. Add one only if it passes Rule 1.

- Dangers: deleting this loses data
- Special values: 0 disables the limit
- Constraints the code cannot enforce: must match the server's port
- Preconditions, error cases, and edge cases
- Side effects: changes to external state, to the input, or to shared resources
- Performance that affects how the caller uses it
- Examples (such as doc tests) that show non-obvious usage
- Concurrency that differs from the default

The concurrency default: separate objects may be used from separate threads, and
a single object must not be used concurrently without external synchronization.
Document only where the code differs:

- Stronger guarantees (safe to call concurrently on the same object)
- Weaker guarantees (hidden shared state that makes even separate objects
  conflict, read-only calls that mutate internally, or calls bound to a
  specific thread)
- Reentrancy (unsafe to call again from a callback or recursively)
- Async behavior (returns before the work completes or defers it)
- Indirect callbacks (triggers listeners, events, or handlers registered elsewhere)
- Ordering requirements (must be called before or after something else)

If a guarantee applies to a whole class or module, state it once there, not on
every function.

### Step 4: Cut

Check every sentence against the rules and delete what fails.

---

## Checklist

Summary only, the rules above are the full rules.

- [ ] Would a reader miss each sentence if it were gone? (Rule 1)
- [ ] Does its length match what readers need, in full sentences? (Rule 1)
- [ ] Is it free of implementation details? (Rule 2)
- [ ] Does it avoid external coupling? (Rule 3)
- [ ] Would it remain true if the implementation changed but kept its guarantees? (Rule 4)
- [ ] Is each signature documented consistently? (Rule 5)
- [ ] Is there a blank line before each doc comment that isn't first in its block? (Rule 6)

---

## Output Format

**When writing documentation:** produce the minimum documentation that passes the
rules, often none, in the language's standard format (docstrings, doc comments,
etc.).

**When reviewing documentation:** first write the Step 2 sentence yourself, before
reading the existing text closely. Then check each existing sentence against it
and Rule 1. List what to delete first, then each remaining violation with its
location, the rule it breaks, and a suggested rewrite. Delete before rewording.
