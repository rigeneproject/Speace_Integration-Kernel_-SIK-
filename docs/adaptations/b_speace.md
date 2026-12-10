# SIK adaptation for `b_speace`: the biological substrate

**Status:** proposed, for founder review. **Base:** SIK `main` at `2f80921`,
root profile `speace-cell-v0.4`. This document changes no charter text,
`Self`, policy, root profile or role, and authorises no run, contact or
implementation.

| Part | State |
| :--- | :--- |
| Bio-electric simulation, organoid/MEA protocols, safety envelope, BCEL, P–Q–B benchmarks | implemented in `b_speace` |
| SIK kernel, profiles, project rules, `AgentHandle` | implemented in SIK `main` |
| Derived profile `b-speace-cell-v0.1` with B-rules | planned, founder-signed |
| Gate adapter in `b_speace` runtime | planned, in that repository |
| Any wetware contact | deferred; conditions in §4 |

## 1. Decision: derive, do not fork

As for `q_speace`: SIK stays the one shared constitution. Adaptation means a
derived profile stricter than the root, project rules shown to connected
agents, and an adapter that puts the SIK gate inside the `b_speace` runtime.
The kernel code is not edited for this substrate.

Hybridisation classical/quantum/biological is not a fusion of runtimes. It is
exchange of proposals, provenance-tagged observations and verifiable results
through the gate, each substrate behind its own derived profile.

## 2. What SIK supplies

| `b_speace` component | SIK function |
| :--- | :--- |
| `bioelectric/` simulators and codecs | Tool operations on the agent's own data, within budget |
| `organoid/` MEA interfaces and safety envelope | Never tier by default; see §4 |
| `interop/` q_speace ports | Proposal-only exchange; no direct substrate coupling |
| `bcel/` functional/accidental gate | Project rules: functional rules kept, metaphor never authority |
| `benchmarks/` P–Q–B | Offline comparison with baseline and uncertainty, vector metrics |
| `continuity/` transfer lab | Proposal and audit evidence only; no identity transfer claim |

## 3. Tiers

| Tier | Depth | Operations |
| :--- | :--- | :--- |
| Read | `d0` | Reports, BCEL catalogue, benchmark summaries |
| Tools | `d1` | Bio-electric simulation and codecs on supplied data |
| Propose | `d2` | Study, benchmark or adapter proposals for founder review |
| Never | — | Wetware/MEA contact, stimulation, viability-affecting control, hidden data, record writes, admission or actuation |

## 4. Conditions before any wetware contact

Cumulative, none waivable by an agent:

1. founder decision naming the accountable person and the exact system;
2. verified licence/terms and ethics/legal assessment recorded;
3. fail-closed safety envelope enforced outside agent control;
4. derived profile with efferent 0 until a root release says otherwise;
5. gate as reference monitor, kill switch bound to capability revocation;
6. provenance, quarantine and joined ledger for every observation.

Simulation stays distinct from a living system; no consciousness or sentience
claim is made or implied.

## 5. Founder decisions

1. Accept tiers and never-list.
2. Approve derived profile scope and B-rules.
3. Decide whether P–Q–B benchmarks run offline as first joint study.
