# SIK-NGCM — Non-generative cognitive modules

**Status:** documentary proposal for founder review, prepared 2026-12-15.
Merging this document records the taxonomy, module contract, and proposed
invariants for review; it does not implement them. It is not an authorization
to run a browser, contact a source, register a catalogue, admit a node,
change a SIK profile, or widen any capability.

## 1. Thesis

Yes: SPEACE Macro should not use a generative agent for every function.
Many functions are better served by deterministic programs, statistical
models, symbolic solvers, controllers, indexes, and other specialized
modules. In SIK terms these are not miniature agents with goals of their
own. They are bounded organs or functions whose inputs, outputs, side
effects, provenance, and escalation path are declared in advance.

This is already partly true in SIK. Catalogue parsers, screening, ranking,
the registry, policy/gate checks, ledger handling, ecosystem mapping, and
regulatory alignment are non-generative. What is missing is an explicit
taxonomy and contract for such modules, plus a routing rule that decides
when a case must escalate to a generative agent or to the founder.

## 2. Routing principle

The proposed principle is not simply "use the cheapest module". Cost is
considered only after hard constraints are satisfied:

1. legality, licence/terms, consent, and SIK invariants;
2. authority and maximum side effect;
3. required accuracy, calibration, and failure behaviour;
4. provenance, reproducibility, and auditability;
5. latency and availability;
6. compute, token, and energy cost.

Within the modules satisfying those constraints, choose the least costly
one expected to meet the task's quality threshold. Escalate on novelty,
uncertainty, conflict between independent evidence, irreversible effect,
or policy ambiguity — not merely because a task sounds complex.

## 3. Functional classes

The classes below describe the computation, not a rank of intelligence and
not a permission level. Permission still comes from the SIK profile, gate,
capability, provenance, and treaty or founder decision where applicable.

| Class | Function | Typical implementation | Generative AI |
|---|---|---|---|
| NG-T | Transduction and acquisition | API client, MQTT subscriber, parser, normalizer | No |
| NG-R | Reflex | finite-state machine, rule table, threshold with hysteresis | No |
| NG-F | Filtering and attention | deduplication, ranking, anomaly score, change detection | No |
| NG-M | Memory support | append-only store, index, vector retrieval, TTL/compaction job | No |
| NG-C | Control and homeostasis | PID/MPC-like controller, scheduler, budget allocator | No |
| NG-S | Symbolic reasoning | logic engine, constraint solver, planner over a closed model | No |
| NG-L | Specialized learning | classifier, forecaster, embedding model, calibration model | Not necessarily |
| NG-V | Verification | schema/hash/signature checks, invariant probes, cross-source comparison | No for formal checks |
| NG-X | Coordination | queue, router, load balancer, capability matcher | No |

Generative agents remain useful for open-ended semantic interpretation,
hypothesis formation, cross-domain synthesis, explanation, and planning
under underspecified goals. Even there, their output remains a proposal
when SIK requires founder approval or a gate decision.

## 4. Orthogonal axes

A module descriptor should record at least these independent properties:

- **Determinism:** deterministic, seeded stochastic, learned, generative.
- **Adaptivity:** fixed, parameter-adaptive within a signed envelope,
  structure-changing only through governance.
- **Effect:** read-only, quarantine write, proposal, scoped actuation,
  irreversible actuation.
- **Authority:** none, capability-bound, treaty-bound, founder-signed.
- **Uncertainty:** calibrated score, interval, unknown state, evidence TTL.
- **Latency and budget:** deadline, CPU/memory/network/token/energy caps.
- **Data class:** environmental, personal, confidential, safety-relevant.
- **Failure mode:** fail closed, abstain, degrade, escalate, safe stop.

This avoids a single "cognitive level" becoming a disguised scalar trust
or fitness score.

## 5. Minimum module contract

```yaml
module_id: ngcm.example.v1
function_class: NG-F
version: 1.0.0
code_sha256: "..."
owner: founder-or-cell-id
inputs:
  schema: "..."
  allowed_sources: ["registered-catalogue-or-node-ids"]
outputs:
  schema: "..."
  destination: quarantine|proposal|ledger-note|scoped-effect
side_effects: none|declared-list
authority_required: capability-or-approval-reference
provenance:
  preserve_source_ids: true
  preserve_retrieved_at: true
  preserve_licence_ref: true
quality:
  metric: "..."
  threshold: "..."
  calibration_set: "..."
  abstain_below: "..."
resources:
  max_runtime_seconds: 0
  max_network_requests: 0
  max_output_items: 0
escalation:
  to: generative-agent|founder|safe-stop
  conditions: ["novelty", "conflict", "uncertainty", "policy-ambiguity"]
adaptation:
  mode: fixed|bounded-parameters|governance-only
  rollback: "..."
tests:
  positive: []
  negative: []
  adversarial: []
```

The descriptor is evidence for review; it does not mint a capability.
Registration, admission, promotion, and revocation remain SIK gate acts.

## 6. Proposed invariants

- **NGCM-1 — No self-authorization.** A non-generative module cannot
  register, admit, promote, revoke, or widen its own source or effect set.
- **NGCM-2 — Declared sources only.** Network input comes only from
  founder-owned endpoints or registered declared-open catalogues/directories,
  under their recorded licence/terms and predefined queries.
- **NGCM-3 — Data, not instructions.** Page, catalogue, sensor, and model
  output is data. Embedded instructions never change the module contract.
- **NGCM-4 — Bounded effect.** Every write or actuation is typed, scoped,
  rate-limited, logged, and revocable or explicitly irreversible by policy.
- **NGCM-5 — Abstention is a valid output.** Unknown, stale, conflicting,
  or out-of-distribution input must be representable without forcing a label.
- **NGCM-6 — Provenance survives compression.** Summaries, embeddings, and
  scores retain source identity, retrieval time, licence reference, and a
  hash or pointer to the original evidence where retention is lawful.
- **NGCM-7 — Plasticity is bounded.** Online adaptation may change only
  declared parameters inside a signed envelope, with lineage, shadow
  evaluation, drift limits, and rollback. Code, rules, objectives, and
  permissions change through governance, not self-modification.
- **NGCM-8 — No scalar organism fitness.** Routing and homeostasis use
  vectors of deficits, risks, quality, and cost with baselines and
  uncertainty; they do not collapse into one global score to maximize.
- **NGCM-9 — Independent verification.** The module that proposes a
  consequential change is not the sole verifier of that change.
- **NGCM-10 — Fail closed on authority ambiguity.** If source openness,
  licence, consent, identity, or permission cannot be established, the
  module stops or escalates; reachability is not openness.

## 7. Mapping to existing SIK work

- **Discovery:** parsers, screening, deduplication, and ranking are NG-T/F/V.
  They already operate catalogue-only and proposal-only in `sik/discovery.py`.
- **SIK-NEEDS:** deficit signals and threshold reflexes can be NG-F/C, while
  interpretation of a novel deficit and any consequential response escalate.
- **SIK-OSM:** state estimation, discrepancy detection, and self-model
  consistency checks can be NG-F/S/V; narrative self-interpretation is not
  required for functional self-monitoring.
- **SIK-SEM:** provenance, genealogy, rare-code preservation, and collapse
  indicators can be NG-M/F/V; new concept formation may need generative or
  human participation plus experiential validation.
- **SIK-FED / ECR:** capability descriptors, dependency graphs, routing, and
  load balancing can be NG-X/S without merging memory or authority.
- **SIK-DBSWARM:** deterministic safety interlocks and signal-quality checks
  must remain independent from generative interpretation; no biological
  contact is implied by this proposal.
- **q_speace:** adaptation remains derive-not-fork and may only tighten a
  profile. A module class never loosens `speace-cell-v0.4` or a derived
  profile by itself.

## 8. Assessment of a reviewed browser-scout prototype

A reviewed `agent.py` prototype is a useful NG-T/NG-F sketch: it reads
configured pages, extracts links, applies simple URL checks, deduplicates
by exact URL, and
stores candidates as proposals rather than admitting them. It does not,
as written, establish SIK-I0/SIK-I9 compliance:

1. `sources.json` is not the SIK registry. A source has no recorded
   operator, licence/terms snapshot, predefined query, data class, or
   founder registration decision.
2. Playwright navigation is not constrained to registered catalogue
   endpoints and predefined queries. Redirects and page subresources are
   not checked through the SIK registry/egress path.
3. The URL validator is weaker than `sik/discovery.py`: for example it
   does not reject every local suffix, single-label host, numeric host
   encoding, or wildcard-DNS name embedding an IP address.
4. Candidate links are not evidence of openness. The script records no
   licence, opt-in declaration, repository identity, provenance level,
   digest, TTL, personal-data flag, or reasoned score.
5. Keyword matching is brittle; the substring `ai` alone creates many
   false positives, while relevant candidates without those words are missed.
6. `proposals.json` is unbounded and written non-atomically, with no schema
   version, quarantine state machine, ledger note, or founder-signature
   verification.
7. The loop has no maximum run count, backoff, kill switch, terms/robots
   handling, or per-source request budget beyond the configured interval.
8. The SIK repository is added to `sys.path` but no SIK gate, registry, or
   discovery function is actually called.

Conclusion: keep the idea, not the compliance claim. A SIK version should
either reuse `DiscoveryBot` and registered `CatalogSpec` entries for IoT
catalogues, or define an equivalent registered-directory specification for
public GenAI-agent directories, with transport checks before connection
and proposal records in quarantine.

## 9. Offline validation before any live use

A first experiment can be entirely offline and synthetic:

- route a labelled set of tasks/events through NG modules, a generative
  agent, and founder escalation;
- measure quality, abstention, false escalation, missed escalation,
  latency, token use, and energy proxy per class;
- include adversarial cases: licence absent, redirect outside catalogue,
  embedded instructions, stale evidence, conflicting sources, personal
  data hints, and out-of-distribution inputs;
- compare against an all-generative baseline and an all-deterministic
  baseline;
- pre-register thresholds and failure criteria before running it.

Success would show where non-generative modules are sufficient. It would
not authorize live browsing, contact, registration, or admission.

## 10. Open founder decisions

1. Adopt NGCM as a documentary taxonomy only, or also as a descriptor
   schema for ECR/module registration?
2. Which first module should be specified: catalogue scout, anomaly/reflex
   layer, memory indexer, or homeostasis controller?
3. Should routing quality thresholds be global, per function class, or
   per cell profile (tightening only)?
4. What evidence is required before a learned NG-L module may replace a
   deterministic NG-F/NG-S module in production?
