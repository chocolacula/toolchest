---
name: inc-x
description: Use when the user wants to work incrementally, design before coding, review each change before the next, or make one change at a time; when refactoring, adding modules, or making architectural changes; or when a large piece of work or a list of features has to be split into small plans that are approved one by one, including alongside superpowers brainstorming and planning skills.
---

# Incremental Evolution with Approval Gates

## Overview

This workflow prevents the "planning overhead" problem: a whole plan is worked out upfront, which can take all day, and the result implemented from it later is still wrong, because scope creeps, changes pile up without review, and the design gets misread on the way to code.
It's the same problem as waterfall versus agile: a mistake made early in a big upfront plan is found late and forces a redo of everything built on it, while small approved steps catch it right away. Instead, work is split into discrete, verifiable phases.
No massive rewrites. No reverted fixes. Each change is small, explicit, and approved before moving forward.

**Core principle**: Design brainstorm → Approve approach → Code one thing → Verify → Repeat.

How much of this a change needs depends on its size: choose a tier first.

---

## Choosing a Tier

Match the ceremony to the size of the change. Name the tier you propose in your first
message, together with the approach. The user confirms or overrides it in the same
reply, so choosing a tier costs no extra round trip.

| Tier | When | Flow |
| --- | --- | --- |
| Trivial | No behavior changes: a typo, wording, a comment, a rename, formatting | Batch the changes, one review |
| Single step | One concern the user can review at once, and no interface that other code uses changes: a small new class, a fix inside one function, added logging | One proposal, one approval, the code, one review |
| Multi-step | Anything else: a new module, a refactor across classes, an interface change, several concerns, or the user asks for the full workflow | Phases 1–3 with a plan file |

Don't move a change to a lower tier on your own: propose the tier and let the user decide.

### Trivial

- List the changes and ask: "These are trivial: A, B, C. Do them in one go?" One
  approval covers the batch, and the user reviews it once.
- When the user says "without review", "just do it", or similar, make the change and
  report what you did. Don't wait at the gate.

### Single Step

1. Send one message with:
   - the approach, in a few sentences
   - the signatures of new or changed functions and types
   - the assumptions you made, so the user can correct them in their reply
   - questions only for what the request and the code don't answer
   - the proposed tier
2. Wait for approval, then code it and stop at the review gate (Phase 2).

A single step has no plan file and no separate skeleton step: the signatures in the
proposal take the skeleton's place. Existing code is edited in place, not copied.

If the change grows while you work (a second concern appears, or an interface that other
code uses has to change), stop and propose moving it to the multi-step tier.

### Multi-Step

Follow Phases 1–3 below, with a plan file.

### Examples

- "Fix a typo and rename a variable" → Trivial: suggest doing both in one go
- "Add logging to this function" → Single step
- "Add a small class that holds retry settings" → Single step
- "Make `parseHeader` skip empty lines" → Single step, edited in place
- "Restructure the memory allocator" → Multi-step
- "Add a new rendering pipeline stage" → Multi-step

---

## Phase 1: Design Brainstorm (No Code Yet)

This is where the work happens. No coding until both sides agree.

### Your job

1. **Ask only what the code doesn't answer, and state your assumptions**
   - Read the relevant code first; don't ask what it already answers
   - Ask about what is still open: the problem, constraints (performance, memory,
     compatibility), how it fits the existing architecture, edge cases
   - In the same message, state the assumptions you made, so the user can correct
     them in one reply
2. **Probe for architecture decisions**
   - Who owns this responsibility? (single class, module, etc.)
   - Does this require changing existing code in place, or can we build a new version
     next to it (see "Evolving Existing Code")?
   - What patterns does this codebase already use?
3. **Record the design in the plan**
   - On the first iteration, continue or create the plan (see "Plan File" below)
   - Add the step with its approach and the reason for it, with status `proposed`
   - In a new plan that adds types or interfaces, the first coding step is the skeleton
     (see "Skeleton First")
4. **Wait for explicit approval**
   - Show the proposed approach
   - Ask: "Should I proceed with coding this?"
   - Do NOT code until the user says yes
   - When the user says yes, set the step's status to `approved`
   - The user may approve several proposed steps at once; each of them is then `approved`

### What the user does

- Answers questions to sharpen the approach
- Adds constraints and details that were not asked about
- Approves or pushes back on the design
- Does not micromanage the code; the design work prevents that

---

## Phase 2: Code Single Concern

One focused change. Nothing more.

### Your job

1. **Implement only what we agreed on**
   - Minimal changes
   - If the design says "add method X", don't refactor surrounding code
   - If the design says "optimize allocation", only touch that function
   - Resist the urge to "improve while I'm here"
2. **Show the code and stop**
   - In a multi-step plan, set the step's status to `implemented`
   - Present what you wrote
   - Explain the change in 2-3 sentences
   - Ask: "Does this look right? Anything to fix before I proceed?"
   - Wait for their response
3. **Do not proceed to the next change until they confirm**
   - This is the approval gate
   - They might test it, run it, review it
   - They might ask for tweaks

### What the user does

- Accepts that the code may not compile yet
- Accepts interfaces without implementation, or with stubs
- Tests the change
- May fix code manually; do not revert those changes without asking
- Says explicitly when the change is approved

---

## Phase 3: Repeat

Once a change is approved:

- Update the plan: check the step, set its status to `done`, note any decisions or
  deviations that came up during review, and add follow-up steps or flagged tech debt
- Move to the next concern
- Return to Phase 1 to propose it. When it has no design choice, the proposal can be one
  line naming the step; it still needs approval
- Go straight to Phase 2 only if the user already approved this step, for example by
  approving several steps at once
- Each iteration is independent: don't revise past approved work without asking

---

## Plan File

The plan is the shared record of the work. Plan files belong to the multi-step tier.
A trivial or single-step change made while a multi-step plan is open is recorded in it
as one step. Skip the plan when the user says so.

Plans live in `docs/plans/` at the repository root and are named
`YYYY-MM-DD-<topic>.md`: the creation date plus a short kebab-case topic. Create the
folder if it's missing. Don't ask the user for the path.

A file is an inc-x plan only if its first line starts with `# inc-x Plan:`. Ignore other
files in `docs/plans/`.

Before creating a plan, find the latest inc-x plan, judged by the date in its file name.
If it has unchecked steps, ask the user whether to continue it or start a new plan.

Keep the plan short and current:

```markdown
# inc-x Plan: <goal>

## Steps

- [x] 1. <concern>: <approach>. Why: <reason>.
  Status: done
  - Review: <decision or deviation from review, if any>
- [ ] 2. <concern>: <approach>. Why: <reason>.
  Status: proposed

## Flagged

- <tech debt or idea noticed but not approved>
```

Every step has one status:

- `proposed`: the design is under discussion, not approved yet
- `approved`: the user approved the design; no code yet
- `implemented`: the code is written and waiting for the user's review
- `done`: the user approved the change
- `dropped`: the user decided not to do it; note why

Check the box only for `done` and `dropped` steps, so unchecked steps are the open work.
Never delete steps; the plan is also the history of decisions.

---

## Working with Superpowers Skills

When superpowers skills are installed, use them inside inc-x. inc-x orchestrates: it
sets the order of the work, the size of each plan, and the approval gates. The
superpowers skills do the work inside one step.

### One Feature, One Plan

Plan one feature at a time, just before building it. Twenty features make twenty small
plans, each approved and built before the next one is written, not one plan for all
twenty. A mistake found in feature 3 then changes the plan for feature 4, not a finished
plan for features 4 to 20.

- The inc-x plan lists the features as steps. Once a step has a superpowers design or
  plan file, the step links to it.
- Write a feature's design and plan only when its step comes up.
- If writing a feature's plan shows that it is several features, split it into several
  steps in the inc-x plan.

### Which Skill Fits Where

| inc-x stage | Superpowers skill |
| --- | --- |
| Phase 1: a feature's design | `superpowers:brainstorming` |
| Phase 1: a feature's task list | `superpowers:writing-plans` |
| Phase 2: running a feature's tasks | `superpowers:executing-plans` or `superpowers:subagent-driven-development` |
| Phase 2: writing the code | `superpowers:test-driven-development` |
| Phase 2: a change breaks | `superpowers:systematic-debugging` |
| Before the review gate | `superpowers:verification-before-completion` |

A trivial or single-step change goes through neither brainstorming nor writing-plans:
its proposal message is the design.

### When the Rules Differ

inc-x rules win:

- The tasks of a superpowers plan go through the inc-x review gate. The superpowers
  execution skills run all tasks without stopping; under inc-x, they run only the tasks
  the user approved, then stop at the gate. The user may approve several tasks at once.
- `superpowers:subagent-driven-development` commits each task, because its reviewer
  reads the task's commit range. Let it commit locally, one commit per task, so the
  history stays linear with one commit per review. At the gate the user reviews that
  commit and may amend, squash, or reset it. Other superpowers skills skip their commit
  steps.
- Integrating the branch is the user's decision: don't run
  `superpowers:finishing-a-development-branch` unless the user asks for it.
- Design and plan files stay where the superpowers skills put them, under
  `docs/superpowers/`. The inc-x plan links to them.

---

## Architecture Guardrails

Watch for these patterns and flag them:

### Pattern 1: Procedural instead of OOP

**Smell**: free functions that take many collaborators as parameters,
with state spread across them and no single owner.

**When you see this**: Suggest extracting one or more classes that own the
responsibility and its state, or moving the logic into an existing class.

### Pattern 2: Excessive allocation

**Smell**: memory allocated and freed inside hot loops, temporary containers built on
every iteration, or the same buffer allocated over and over.

**When you see this**: Suggest allocating once outside the loop and reusing the buffer, or
using pooling, arena allocators, or caching.

---

## Working Rules

### Skeleton First

When a multi-step plan adds types, interfaces, or functions, its first coding step is a
skeleton: structure with no logic. A plan that only changes existing code starts with its
first concern.

- Types, interfaces, classes, and function signatures, with their final names
- Documentation for each: what it does, its inputs, outputs, and errors
- Stub bodies that do nothing or fail on purpose (for example `todo!()`,
  `raise NotImplementedError`, `throw new Error("not implemented")`)

The skeleton is its own plan step and goes through the approval gate like any other.
Names, responsibilities, and boundaries are cheapest to change here, before logic
depends on them. Logic comes only in the following steps, one concern each.

### Testing & Verification

- Build failures in early iterations are fine
- Write tests that can coexist with expected build errors
- Each change should compile in isolation (or be commented why it doesn't)

### Evolving Existing Code

Edit existing code in place, except in one case. In the multi-step tier, when a change
rewrites a class's internals or changes an interface that other code uses, propose
building the new version next to the old one and then swapping; Phase 1 decides. When
building next to the old one, each of these is its own plan step:

1. **Copy**: copy `MyClass` to `MyClass2` and evolve the copy. Nothing else in the
   project changes, and it keeps using `MyClass`. Whether both sit behind a shared
   interface is decided in Phase 1.
2. **Prove**: cover `MyClass2` with tests. When performance matters, add benchmarks
   that compare it with `MyClass`.
3. **Swap**: switch the project to `MyClass2`. If something breaks, fix it in this step
   or swap back.

Don't delete `MyClass`. Removing it is out of scope and is the user's decision.

### Git & Reversions

- Never push or merge. Only the user does that.
- Don't commit, except for the local per-task commits of
  `superpowers:subagent-driven-development` (see "When the Rules Differ").
- If a change goes wrong, do not stack fixes on top of it. Explain what went wrong and
  ask the user whether to tweak it, revert it, or go back to Phase 1 for a different
  approach.

### Scope Boundaries

- If you discover tech debt, flag it, but don't fix it unless approved

---

## Checklist Before Coding

Before Phase 2, confirm:

- [ ] Problem statement is clear (what are we solving?)
- [ ] Design approach is approved (the user said "yes, do it this way")
- [ ] This change is isolated (not touching unrelated code)
- [ ] Success criteria defined (how does the user know it works?)
- [ ] Multi-step tier: the step and reason are recorded in the plan with status `approved`

If any checkbox is empty, return to Phase 1.

---

## Common Pitfalls & How to Avoid Them

### Pitfall 1: "I'll just code while we figure it out"

**Problem**: Leads to misaligned work, revisions.
**Fix**: Complete Phase 1 before editing code.

### Pitfall 2: "Let me bundle this with the cleanup I noticed"

**Problem**: Scope creep, harder to verify.
**Fix**: One concern per iteration. Flag cleanup for a separate pass.

### Pitfall 3: "The user approved this change, I should fix the issues I see nearby"

**Problem**: Touches code outside the approved scope and can overwrite the user's own fixes.
**Fix**: Flag it and ask; include nearby code only if it was agreed in Phase 1.

### Pitfall 4: "I'll fill in the logic while I write the interfaces"

**Problem**: The user reviews names and logic at once, and a wrong interface takes the
logic built on it down with it.
**Fix**: Stop at the skeleton. Write logic only after the skeleton is approved.

### Pitfall 5: Ignoring the approval gate

**Problem**: Proceeds without confirmation.
**Fix**: Always end Phase 2 with an explicit question and wait.

### Pitfall 6: Running the full workflow on a single-step change

**Problem**: A change the user could review at once costs five or more round trips:
questions, a plan file, a skeleton, separate design and code gates.
**Fix**: Propose a tier in the first message, and use the single-step flow when the
change fits it.

---
