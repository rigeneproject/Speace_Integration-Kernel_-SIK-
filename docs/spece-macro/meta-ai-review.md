# Review of the Meta AI organism proposal

**Status:** proposed integration review, 2026-12-09. The forwarded analysis is
useful as a vision, but several claims are not present in this repository and
must not be treated as implemented.

## Accept

- Fragmentation is technical, economic and political; solving only protocols
  is insufficient.
- A living blueprint can show systems, missing interfaces and integration
  tasks to engineers, policymakers and agents.
- A minimal shared protocol is the right direction, analogous in ambition to
  TCP/IP but with identity, consent, capability and revocation built in.
- Incentives and reciprocity are necessary; actors will not join from ideology
  alone.

## Amend

| Proposal | SIK-compatible form |
| :--- | :--- |
| Global `AffectiveState`/fitness | Multidimensional fitness vector with uncertainty; no single global score and no claim to measure planetary welfare |
| `EvolutionaryEngine` needs | Mission/objective library with lawful basis, accountable person, baseline and stop rule; objectives are not authority |
| `SpeaceGraph` | Ecosystem map plus blueprint graph; edges are evidence-backed proposals, not assumed flows |
| NATS + ActivityPub + DID bus | Candidate transports/identity layers to assess; charter §6 already specifies MCP/WebSocket/MQTT and signed envelopes. No bus is neutral merely because it is federated |
| SOP `ANNOUNCE/REQUEST/PROVIDE` | Useful minimal messages, but acceptance still needs treaty/adoption, gate admission, capability, quarantine, revocation and exit |
| Dashboard ROI/fitness gains | Show scenarios with baseline, uncertainty, trade-offs and attribution limits; never invent percentages |
| Automatic isolation if fitness falls | Quarantine/revocation only under pre-agreed treaty, safety rules and accountable authority; no global immune controller |

## Reject or defer

- **FTO fitness token:** rejected for now. A transferable token redeemable for
  compute, energy or data would create payment/e-money/crypto-asset,
  gaming, capture and accountable-person issues. SREIL E0 service credits are
  the narrower substitute: resource-denominated, non-transferable outside the
  federation, non-convertible, capped, expiring and voidable, subject to legal
  review.
- **E-SAC as already built:** no `E-SAC`, `AffectiveState`,
  `EvolutionaryEngine`, `SpeaceGraph` or `SafeProactiveGate` implementation
  was found in SIK `main` at `8e002ce`. If it exists elsewhere, it needs a
  repository, licence, tests and audit before integration.
- **Species needs such as colonisation:** not a SIK objective unless adopted
  through legitimate governance. Survival language must not override rights,
  sovereignty or safety.
- **One organism, one controller:** SPEACE Macro remains a federation of
  consenting cells. The blueprint coordinates; it does not command.

## Concrete next step

`blueprint.yaml` defines twelve systems, a fitness vector, an integration-task
template and SOP v0.1 message boundaries. The next engineering step is not a
global bus. It is a three-cell founder pilot that exchanges signed
`ANNOUNCE/REQUEST/PROVIDE` fixtures offline, proves rejection/revocation, and
publishes one evidence-backed integration task.
