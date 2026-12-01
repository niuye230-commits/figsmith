# Spec `nips_agent_004`: Reasoning & Tool-Use Agentic Loop Diagram

- **Venue / Fit**: NeurIPS / ICML full text-width (`1440 x 720`, aspect ~2.0:1)
- **Domains**: `machine-learning`, `agents`, `reasoning`, `tool-use`

## 1. Functional Role
Closed-loop systems diagram (`pipeline_overview`, `module_architecture`)
illustrating an autonomous LLM agent interacting with memory, external tools,
environment observations, and a verifier/critic before emitting final output.

## 2. Layout Skeleton
- **Hub-and-Cycle Composition**:
  - Left entry: User Task / Environment State entering a central **Agent Core**
    (Planner / Policy).
  - Central clockwise loop: `Plan -> Act (Tool Call) -> Observe (Env Feedback) -> Critic / Reflect -> Plan`,
    arranged on a clean rectangular or rounded-track orbit with numbered step pills (`1`, `2`, `3`, `4`).
  - Bottom or top auxiliary strip: Persistent **Memory / Context Store** connected
    via bidirectional vertical read/write arrows.
  - Right exit: Conditional gate (`Pass?`) branching to `Final Verified Output`
    (green/teal solid) or looping back (`Revise`, dashed amber).

## 3. Color Palette & Typography
- **Primary**: `#1D4ED8` (Agent Policy / Planner), `#0F766E` (Tools / Environment)
- **Accent**: `#D97706` (Self-Critic / Reflection / Revision loop)
- **Neutral**: `#F8FAFC` loop canvas, `#E2E8F0` memory store, `#0F172A` ink.
- **Typography**: `Arial` (`Bold` 18px role headers, `Regular` 16px compact action
  annotations along loop edges, circular numbered step badges `18px`).

## 4. Core Visual Primitives
- `numbered-step-pills`: High-contrast circular step markers (`1`, `2`, `3`, `4`)
- `closed-loop-track`: Clean orthogonal cycle arrows with zero crossing collisions
- `decision-gate-diamond`: Compact vector diamond (`Verified?`) with `Yes`/`No` exits
- `memory-cylinder-card`: Clean database/memory block with bidirectional arrows
- `tool-pill-group`: Stacked mini-pills (`Code`, `Search`, `SQL`) inside the Tools box
