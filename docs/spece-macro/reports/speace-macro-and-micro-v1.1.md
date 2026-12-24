# SPEACE Macro and SPEACE Micro

## Federated coordination, local adaptation and governed organismic coupling with SIK and q_speace

**Rigene Project — Scientific and Engineering Report 1.1**
**Working paper for technical review**
**Roberto De Biase / Rigene Project**
**23 December 2026**

> **Version note.** Version 1.1 clarifies the relation between the potential web
> substrate, governed coupling, spatial representation and federation. It adds
> the offline SIK-ORGINT coupling mechanism and a proposed local prototype to
> the architecture and research programme. It does not broaden the experimental
> claims reviewed in version 1.0. The evidence review remains fixed to the
> project files and trace datasets available on 22 December 2026 and to the
> repository revisions listed in the source register.

**Licence.** © 2026 Roberto De Biase / Rigene Project. This report is licensed
under the [Creative Commons Attribution 4.0 International licence](https://creativecommons.org/licenses/by/4.0/).
Code in the linked repositories remains under the licence stated in each
repository.

---

## 1. What SPEACE is designed to do

*Can independent systems benefit from one another's observations while each
owner retains control over what changes locally?*

### Abstract

SPEACE Macro is the proposed system of governed relationships among
autonomously administered participants and coupled components, immersed in the
potential cognitive-computational substrate of the web. The substrate is not
the federation: most web processes remain environment until a declared, lawful
and revocable coupling relationship is established. SPEACE Micro is the local
advisory function that interprets evidence, revises a model of the situation and
ranks proposals or abstains. The SPEACE Integration Kernel (SIK) mediates
participation, authority, coupling, revocation and audit. The q_speace
repository supplies experimental mechanisms for the Micro role. A single
installation can contain all three functions. [K1, K2, Q1]

The long-term organismic framing adds two distinctions. First, the whole web is
treated as a potential cognitive-computational substrate, not as a system
already integrated or placed under SIK authority. A web process becomes part of
the governed system only through a declared, lawful and revocable relationship.
Second, virtual reality is proposed as a shared spatial representation: a
versioned model that humans and AI systems can inspect and query, not as the
represented reality and not as a controller. [K5]

SIK-ORGINT is an offline specification for the missing coupling mechanism. It
proposes how heterogeneous components could become organs under governed
contracts and defines a local prototype, ORGINT-MIN, for testing stable
integration against baselines. Neither the coupling mechanism nor the value of
the VR representation is established by the experiments reviewed here. [K6]

This paper examines code, policies and experimental records, then proposes a
way to connect the components. A review of the EXP-N1 log confirms that all 59
entries form a consistent chain. In the T259 language benchmark, adaptive
routing completed 18 of 18 episodes with 36.7% fewer output tokens than the
always-slow baseline. In T265, prior experience increased failures on an
unfamiliar vocabulary from 49 to 77. These findings make the conditions for
reusing memory a central engineering question. [L1, Q6, Q8]

No reviewed experiment establishes general intelligence, sustained improvement
across domains, stable organismic integration or a deployed planetary
federation. The next studies should compare memory-enabled advice against a
strong verifier at the same budget, measure whether any gain survives
coordination between separate owners, and test governed organismic coupling in
a local cell against single-agent, deterministic, uncoordinated and
human-orchestrated baselines.

### Reading guide

| Sections | Question | Main evidence |
|---|---|---|
| 2–4 | What do substrate, Macro and Micro represent, and who can decide? | Architecture and research context |
| 5–7 | What can an admitted or coupled component do? | SIK code, root profile and offline coupling specification |
| 8–11 | How does a local adviser adapt, represent space and exchange evidence? | q_speace, spatial representation and interface design |
| 12–15 | What did the experiments actually measure? | Ledger and trace analysis |
| 16–18 | How could memory, federation and organismic coupling be tested separately? | Worked case and proposed protocols |
| 19–21 | Where can the claims be checked? | Repositories and literature |

### Evidence convention

“Defined” marks a programme-level distinction. “Specified offline” marks a
mechanism described in a specification without a claim that it has been
implemented. “Implemented” refers only to code or mechanisms present at the
reviewed revision. “Reported” attributes an observation to the project.
“Recomputed” means arithmetic or consistency checks on stored records.
“Proposed” identifies a design or experiment introduced for evaluation. “To
verify” marks a claim requiring a test, replication or founder decision. A
definition or offline specification does not upgrade the evidence for an
experimental result. No live service or hardware trial was rerun for this paper.

---

## 2. Two scales of one research programme

*The distinction between Macro and Micro concerns responsibility. A local
adviser may run in the cloud. A federation can be studied on one laptop.*

### Substrate, environment and governed system

**Substrate.** The potential cognitive-computational substrate includes web
processes such as operating systems, runtimes, software, APIs, protocols,
databases, content, blockchain systems, smart contracts, transactions, events,
telemetry and mediated human or institutional interactions. [K5]

**Environment.** Most of that substrate remains environment. It may be open and
usable under recorded terms, closed or unauthorised, or hostile and
pathological. Inclusion in the substrate implies neither membership, consent,
trust nor SIK authority.

**Governed system.** A component enters the governed system only through a
declared relationship that identifies its operator, function, lawful basis,
limits, feedback, audit and revocation path. Connection is not integration. A
component is connected when it can exchange data or invoke an interface. It is
integrated only when it performs a bounded function inside a persistent cycle
of perception, representation, memory, coordination, proposal or action,
observed outcome and revision, under a governed and revocable coupling
contract. [K6]

### SPEACE Macro

Macro is the proposed system of governed relationships among autonomously
administered participants and coupled components. It includes the digital
environment that carries observations and calculations, the organisations that
define objectives, and the equipment those organisations operate. The long-term
scope extends to infrastructure, industrial production, environmental sensing,
distributed computation and robotic systems. A web service can affect the
system through information even if it never joins a federation. [K1, Q1]

A useful unit of analysis is a decision that crosses an ownership boundary. For
example, a heat producer discloses an available energy range, a second site
publishes a time window, and both assess a match. Each has information the other
lacks. Each can refuse, withdraw or limit what it shares. The federation
succeeds only if coordination helps under those conditions.

### SPEACE Micro

Micro is a local advisory function, not a single model or repository. It turns a
local history into advice. Its input can include observations, prior failures,
resource constraints, a spatial representation and a model of possible actions.
Its output can be a prediction, a ranked alternative, a request for evidence or
an abstention. q_speace is one experimental line; deterministic solvers,
verifiers and other local components may perform parts of the same function.
[Q1–Q4]

SIK is not the brain of Macro. It is the proposed kernel for interconnection,
governance, homeostasis and defence that makes coupling inspectable and
revocable.

### How the scales interact

Consider a city district with an air-quality feed, a transport planner and a
public information service. Macro describes who supplies data, who may reuse it
and who can issue a public notice. Micro can compare a reading with past sensor
failures, place it in a spatial representation and flag a likely fault. The
district can still decline publication. The same separation applies when
participants are software services with no physical equipment.

### Terminology and lineage

The cellular repository uses the Italian name “Super Entità Autonoma Cibernetica
Cellulare Evolutiva”. Earlier prototypes and the English-language speace
repository use other expansions. This paper keeps SPEACE as the programme name
and identifies implementations by repository and revision. The q prefix
reflects the quantum research lineage. Most mechanisms discussed here run on
classical hardware. [R1–R3, Q1]

### Scope of the ambition

Paradigm 6.0 frames human, technical and ecological co-adaptation as a design
goal. A “planetary” scope describes potential coverage. Establishing such
coverage would require adoption, interoperable policies and measured outcomes
across independent operators. [K1, Q1]

**Figure 1 — Layered architecture, proposed.** Potential web substrate →
classified environment → coupling contract → organ or cell → Micro adviser and
spatial representation → verification and SIK gate → bounded action or
abstention → observed outcome or withdrawal → Macro federation among local
authorities → evidence against baselines. The figure describes the proposed
architecture; it does not claim a live planetary system.

---

## 3. A federation with local authority

*Each participant maintains its own identity, policy, evidence and right to
refuse. Advice travels through an interface that preserves these boundaries.*

| Term | Meaning in this report |
|---|---|
| Participant | A party or system retaining its own authority in a federation |
| Component | Any identifiable process, service, model, sensor, archive or device |
| Node | A component registered or admitted in a cell with a function and depth |
| Organ | A component performing a bounded function under an active coupling contract |
| Cell | A bounded set of organs or agents with its own responsible party, gate, memory, ledger, budget and right of exit |

A participant may contain several cells; a cell may contain several organs; an
organ need not be an agent; and a node may exist without demonstrated
organismic integration.

**Figure 2 — Proposed composition of two SIK cells.** The arrows carry evidence
and proposals. Each review process ends with a local decision. This diagram
makes no claim of a live connection. [K1–K4]

### A system, an instance and a peer

Under charter decision D0, instances of one system share a versioned identity
called Self. Their keys and operating environments can differ. The gate still
examines each requested permission. Separate projects retain separate roots of
authority. A treaty can name the counterpart, permitted functions, maximum
integration depths and expiry. Its scope bounds the local decision. [K2, §§1, 6]

### What crosses the boundary

A participant can send a time-bounded claim, the evidence needed to interpret it
and a reference to its origin. The recipient validates the record, applies local
restrictions and decides what to do. Acknowledging receipt means only that a
message arrived. A separate event should record review, acceptance, refusal or
withdrawal.

### What remains local

Keep model state, unrestricted sensor logs, credentials and physical controllers
under the owner's administration. If the connection fails, expire pending
offers, retain the last verified observation with its age, and mark dependent
estimates stale. The proposed protocol forbids treating silence as agreement.

### Different limits that must not be collapsed

SOAGS places Micro at advisory authority levels L0–L1. SIK depths d0–d3 describe
operations within a function. Risk bands classify a use as B1 for low-impact
observation, B2 for cases such as reversible external writes, or B3 for
safety-relevant or potentially irreversible effects. Provenance classes P0–P4
describe the basis for identifying or recognising a source. Coupling classes
describe the governed relationship with a component: AC0 documented observation,
AC1 open usable environment, AC2 proposal-only coupling, AC3 bounded operational
coupling and AC4 federation. [K1, K2, K6]

These dimensions answer different questions. They are not depths, trust scores,
risk bands or measures of consciousness, and they do not add up to an
integration score. A shallow read can still expose sensitive information. A risk
assessment can add requirements but cannot grant a capability.

---

## 4. What the biological analogy predicts

*The term “organismic” becomes useful when it predicts a measurable change after
a component is removed, impaired or replaced.*

### From metaphor to a test

SOAGS v0.2, the Symbiogenetic Organismic Architecture & Governance
Specification, describes the reference architecture. Its working hypothesis
H-SOAGS-1 concerns integration at equal cost. The charter takes precedence for
normative rules. Because members retain their own identities and can leave, the
analogy to cooperating participants in an ecosystem has a clear limit. [K1,
§§0–5]

| Concept | Engineering interpretation | Test that can fail |
|---|---|---|
| Sensory input | Afferent node with a source, timestamp, unit and licence | Remove freshness metadata; the receiver should withhold its estimate |
| Functional specialisation | A model interprets a request, a solver checks feasibility and a reviewer verifies the evidence | Replace specialised roles with identical workers at the same budget |
| Homeostasis | A controller keeps resource use within defined operating limits | Apply a load spike and measure time outside limits and recovery time |
| Plasticity | Experience changes routing, a reusable plan or a local representation | Reset memory or shuffle its contexts; test retained benefit on unseen cases |
| Cooperation | Independent participants coordinate under constraints | Compare against isolated planning and a shared-information baseline |
| Organ | A heterogeneous component performs a bounded function under a coupling contract | Replace the contract with an ungoverned interface at the same budget; attribution, revocation or stability should worsen |
| Spatial representation | Versioned spatial claims support shared inspection and scenario comparison | Compare VR/scene-graph advice with tables and text containing the same data; measure localisation, interpretation and choice errors |
| Degradation | Loss or revocation of an organ produces declared reduction, uncertainty or stop | Remove or revoke an organ without warning; the system must not silently substitute an unauthorised source |
| Closed loop | Perception, representation, proposal, verification, bounded action and observed outcome remain linked | Break outcome observation; dependent claims must become stale or unavailable |

### Relation to established work

W3C Web of Things separates descriptions of interactions from the underlying
devices. PROV-DM distinguishes entities, activities and agents. Those
distinctions help record what a sensor exposes and who transformed its data. A
SIK profile adds project-specific admission rules. Standards alignment requires
separate conformance tests. [S1–S3]

Reflexion studies agent improvement through textual feedback, while
continual-learning research examines interference during parameter updates.
SPEACE should identify precisely which object changed in each test. A better
prompt, a corrected plan and a modified network are three different experimental
interventions. [S4, S5]

### Scientific criterion

If the advantage disappears when peers receive equal information and compute, the
study supports a resource or information effect. It does not isolate a
contribution from organismic coordination.

---

## 5. Admission, provenance and capabilities

*SIK controls which source can enter the system and which operation that source
may perform. An agent's confidence has no place in this decision.*

### The admission sequence

The registry records identity, declared function and the basis for using a
resource. SIK-I0 excludes access based solely on technical reachability.
Discovery reads registered catalogues, filters entries and produces suggestions.
Adoption and admission are separate decisions. A message of unknown origin can
arrive through an authorised broker and remain quarantined. [K2–K4]

| Class | Basis used in the charter | Base trust | Unattested |
|---|---|---:|---:|
| P0 | Anonymous content via an allowed source | 0.10 | 0.10 |
| P1 | Operator declares the relevant use open | 0.30 | 0.255 |
| P2 | Recognised party vouches for the source | 0.50 | 0.425 |
| P3 | Verified identity and contractual relationship | 0.70 | 0.595 |
| P4 | Founder controls configuration and keys | 0.90 | 0.765 |
| X | Unauthorised or misconfigured resource | Excluded | Excluded |

**Table 1.** Values calculated from `speace-cell-v0.4` before anomaly penalties.
They are configured policy scores, not calibrated probabilities of good
behaviour. [K3]

\[
\tau(n,t) = b(P) \times a(n) \times 0.5^{m(n,t)}
\]

Here `b` is the base score, `a` is 0.85 for an unattested P1–P4 node and 1
otherwise, and `m` counts anomalies within the 30-day policy window. A separate
check blocks promotion after an anomaly at the current depth. The kernel also
checks function, capacity, provenance floor, elapsed dwell, observations and any
applicable guards. [K3]

The policy score must not be reused as a general trust, fitness or integration
metric.

### A refusal that matters

An unattested P3 associative node scores 0.595 without anomalies. The d2
proposal row requires at least P3 and a score of 0.70. This node meets the first
condition and fails the second. Even an attested P3 that reaches 0.70 must
satisfy every other check.

### Capability lifecycle

An accepted admission produces scoped capabilities. The kernel records the
decision before exposing the grants. The caller must present a valid capability
for the holder, action and resource. Compare NIST's resource-focused access
model. [K2, K3, S10]

### From admission to coupling

Admission decides whether a node may enter a cell and which operations it may
perform. Coupling is broader: it governs the continuing relationship between a
cell and a heterogeneous component. SIK-ORGINT specifies this relationship
offline; it is not implemented as a general coupling mechanism at the reviewed
revision. [K6]

A coupling contract should identify the component and responsible operator,
function and coupling class, lawful basis or treaty, inputs and outputs, data
classes, allowed and forbidden effects, budgets, identity binding, validity and
dwell, health signals, audit references, stop conditions, suspension,
revocation, exit and data return or deletion. Every expansion of function, data,
effect, duration or budget is a new decision, not an expansive interpretation of
the previous one. Expiry or withdrawal of terms suspends the coupling until a
new assessment reactivates it.

The proposed lifecycle is:

> Documented discovery → identification → description → assessment → role
> proposal → authorisation or treaty → quarantine and dwell → gradual
> activation → operation and review → suspension, revocation or exit.

Discovery is limited to founder-owned components, declared open catalogues or
official/opt-in sources. It does not authorise scanning, probing, unsolicited
handshakes or default credentials. Publishing a descriptor is not consent.

Organ and cell health should be reported as a vector: availability, latency,
errors, data drift, audit completeness, budget consumption, dependencies,
incidents, revocation time and model–reality divergence. No single indicator
declares the system healthy, trusted or integrated.

---

## 6. What profile v0.4 permits

*Read the function matrix together with the limits in Self. A defined action can
remain unreachable under the selected root profile.*

| Function | Node cap | Max. | Operations within the ceiling |
|---|---:|---|---|
| Afferent | 32 | d1 | d0 reads and quarantines input; d1 permits a write to the perception buffer |
| Associative | 4 | d2 | d0 reads quarantined output; d1 permits a tool call; d2 permits a proposal to cognition |
| Efferent | 4 | d0 | Status observation only; neither scoped nor irreversible actuation is available |
| Regulatory | 4 | d0 | Ledger-state reading only; attestation and vouching remain above the ceiling |

**Table 2.** File-level configuration of `profiles/speace-cell-v0.4.json`. The
caps describe potential slots, not a census of connected nodes. [K3]

### Time and scope

The policy sets dwell intervals of 86,400 seconds before d1 and 604,800 seconds
before d2. The capability lifetime is 604,800 seconds. Elapsed time makes a
request eligible for evaluation. It never schedules a promotion. The profile
also sets `max_proposals` to 10 and lists openSenseMap, Sensor.Community, Hamburg
EV charging and Fintraffic road weather catalogues. [K3]

### Why the distinction changes the architecture

The matrix includes an associative d3 operation, `update_belief`. The root
profile caps associative nodes at d2. An ordinary adviser can therefore propose
a correction without acquiring a direct write path into a governed belief store.
A Micro experiment that saves local state needs a separate integration review
before treating that state as shared evolution memory. [K2–K4]

### A version boundary worth preserving

The SIK example `examples/q_speace_cell.py` derives from v0.1, narrows the
catalogue set, delays promotion to three days and limits proposals to five. It
builds an offline kernel and displays an agent guide. Reproducing that example
checks profile derivation. Connecting a current q_speace runtime to a v0.4 cell
requires its own test. [K4]

### Agent-channel boundary

SIK-ACHAN specifies an authenticated agent channel and kernel persistence
offline. At the reviewed SIK revision, the F2 local channel is present as a
fixture-based implementation with a synthetic node and ephemeral test key. It
does not establish a persistent real associative node, production identity,
kernel restore, founder registration or ORGINT implementation. Those remain
separate gated steps. [K7]

### Derived profiles

SIK-I10 permits a child to tighten its parent's limits. A team that needs broader
permissions must submit the change through the root governance process.

---

## 7. Changing state and reversing mistakes

*Revocation can stop future use of a permission. Recovery also has to account
for information already derived from the revoked source.*

### Which mechanism owns the decision?

The evolution governance process (EGK) specifies who may propose, assess, verify
and approve a change. The SPEACE-GGF framework describes shared governance
principles. SIK supplies the enforcement mechanisms. The charter marks some
verification probes as pending. A documented rule and an automated guarantee
therefore require different evidence. [K1, K2, §19]

| Change | Required route | Boundary |
|---|---|---|
| Belief or context | X-A via `belief_update`, with a store-specific drift threshold κ | A permitted writer stages the delta; drift above κ holds it for governance |
| Identity or profile | X-B signed root release or X-C stricter derived profile | A model cannot enlarge its own permissions |
| Code or invariant | X-D reviewed pull request; X-G charter change first for a weaker invariant | Separate proposer and verifier; retain the previous revision for rollback |
| Membership | X-E registration, admission, promotion, quarantine or revocation | A promotion request creates a review item |
| Model or provider | X-F founder decision and ledger note | Provider weights are outside the belief-store interface |

### Ledger and rollback

In the inspected belief channel, staging computes drift without changing the
store. A commit applies a delta at or below κ or holds it above κ. Removing a
source rebuilds affected stores from retained deltas. A downstream summary
derived from several sources needs explicit dependencies if its origin is to
remain recoverable. [K3, K4]

### Proposed acceptance test

Inject observation A, derive estimate B, then use B and an independent input C
to produce recommendation D. Revoke A. Verify that B and D become unavailable or
are recomputed, that C remains available and that the audit history still
explains the decision. Repeat after a restart and at a disconnected peer.

### Limit of reversal

A local record can be reconstructed. A copy already disclosed to a peer requires
a withdrawal protocol. A physical effect may require compensation. None of these
properties follows solely from a valid ledger chain. Revocation is complete only
when future permissions are invalidated, queues and derived claims are handled,
data obligations are discharged and the remaining system either continues or
degrades in a declared way.

---

## 8. Inside the local advisory loop

*q_speace combines symbolic checks, model calls and local state. The useful
engineering question is when an extra inference step changes the answer.*

### Observation and revision

An agent receives a message about a current task. A grounding adapter restricts
interpretable facts to a declared symbol registry. It can distinguish an
assertion from the retraction of a prior assertion. The bridge tracks observation
provenance and can quarantine circular evidence. This reduces the risk that a
model treats its own previous proposal as an independent observation. [Q2]

**Figure 3 — Functional reading of the language-revision pathway.** A failed
check can lead to escalation or abstention. The SIK gate remains outside the
reasoning loop. [Q2, Q6]

### Two routes through the same task

A routine affirmative dispatch can use a short extraction path. A correction,
negation, unexpected observation or low-confidence result may warrant more
computation. The slower path uses separate extraction and criticism roles with
deterministic checks. The roles can share one underlying model, so their errors
may be correlated. [Q2, Q6]

Suppose a facility first reports that route A is open and later retracts that
statement. Adding “route A closed” to a list can leave the original plan intact.
A revision-aware planner removes the unsupported precondition, checks whether a
valid suffix survives, and either repairs the affected steps or abandons the
plan. T252–T253 describe reusable, role-based plan fragments and bounded repair.
[Q3]

### From a swarm to a division of labour

In a proposed cognitive swarm, an extractor can be a language model, a planner a
deterministic search algorithm, a memory service a graph of episodes and a
verifier a separate rules engine. Measure the effect of replacing each role while
holding its inputs constant. The local Ollama swarm is a useful dialogue testbed
for this comparison. Its existence alone says little about the contribution of
any one role. [R2, R6]

### Where grounding stops

The registry and mutually exclusive predicates encode prior engineering work.
Successful extraction into this vocabulary leaves open whether the system can
discover an unfamiliar concept, infer a missing rule or distinguish two meanings
of the same word. [Q7]

---

## 9. Belief pooling and functional plasticity

*A concentrated belief can reflect duplicated evidence. A durable memory can
preserve an error. Both mechanisms need tests against independent observations.*

### The Informational Logical Field

The ILF implementation combines equal-length belief vectors over a common set of
alternatives. For nonnegative weights \(w_i\), define \(z\) for each alternative
\(j\) and normalise over \(j\). The expressions below omit optional temporal
smoothing. [Q4]

\[
z_j = \sum_i w_i \ln(\max(p_{ij}, 10^{-12}))
\]

\[
q^*_j = \exp(z_j) / \sum_k \exp(z_k)
\]

\[
H(q^*) = -\sum_j q^*_j \ln(q^*_j)
\]

\[
\phi = 1 - H(q^*) / \ln(\max(K, 2))
\]

\(K\) is the number of alternatives. For positive probabilities this is the
entropy-based coherence calculation, up to numerical clipping. The
implementation subtracts the largest log score before exponentiation. Optional
exponential smoothing can act on the distribution and the coherence scalar
separately. The coherence scalar is a local diagnostic, not a general trust or
integration metric.

### A counterexample to confidence by consensus

With unit weights, one source assigning (0.8, 0.2) produces a first-option
probability of 0.80. Duplicating that source yields \(0.64 / (0.64 + 0.04) =
0.941\). The apparent confidence rose without another measurement. Track shared
origins, test with duplicated inputs, and measure calibration against outcomes.
For binary forecasts, report the mean squared probability error, or Brier score,
alongside coverage. [S6]

### What should count as adaptation?

| State that changes | Possible mechanism | Evidence needed |
|---|---|---|
| Working state | Revise a fact or repair a plan within one episode | Trace the invalidated fact to the changed decision |
| Persistent memory | Retrieve a relevant failure after a restart | Compare with a reset and with deliberately mismatched memories |
| Structure | Change routing, an edge or a reusable skill under review | Remove the change and show that the benefit disappears on held-out tasks |
| Weights | Train a controlled model through a separate release route | Measure retention, transfer and regressions with the prior checkpoint |

**Table 3.** Proposed distinctions for kernel-level plasticity. A retrieval gain
alone establishes a narrower effect than a persistent structural change.

---

## 10. Digital DNA, runtime and resource limits

*The programme uses biological language at several levels. Each claim should
name the software object that changes, its permitted range and the test for
keeping it.*

### Genome and epigenome

For SIK, the closest analogue of a digital genome is the combination of Self and
the root trust policy. A derived profile can add restrictions. In q_speace T234,
a constitutional record binds invariants such as human approval, bounded energy
and reversible changes. A separate epigenetic record represents adjustable state
with history and decay. These records have different schemas and owners. [K1,
K4, Q5]

| Object | Owner or authority | Permitted variation | Test for keeping it |
|---|---|---|---|
| Self | System identity under charter governance | Versioned identity change through the required route | Identity, keys and permissions remain attributable after change |
| Root trust policy | Founder/root governance | Signed release; derived profiles may only tighten limits | No model or child profile enlarges its own permissions |
| Constitutional record | q_speace experiment governance | Invariants change only through a separate reviewed release | Human approval, bounded energy and reversibility remain enforced |
| Epigenetic record | Local runtime or experiment owner | Adjustable state with history, decay and expiry | Benefit survives held-out cases and disappears or changes predictably when removed |

“Digital DNA” should not be used as a single undefined object covering all four
rows.

Evolutionary Digital DNA – Cosmic Virus Theory (EDD-CVT) motivates variation and
cumulative selection. SOAGS §5.4 notes that the printed update rule lacks
selection. Charter §19 instead requires observation, interpretation, a testable
hypothesis, independent verification, governance, controlled application and
evaluation. The Biological-Cybernetic Equivalence (BCEL) catalogue applies a
related discipline by retaining a functional rule only where the analogy has an
engineering interpretation. [K1, K2, Q4]

### The T268 runtime

T268 provides a long-lived process with a declared environment, policy and
layers. A validated configuration selects components. The runtime exposes a
model gateway, a versioned SQLite store, events, stop conditions and cumulative
resource limits. A disabled layer can occupy the same position as an identity
operation, making controlled comparisons easier. Its scope is execution
infrastructure. [Q9]

| Measure | Interpretation and limit |
|---|---|
| Tokens and elapsed time | Report input and output separately and include retries; compare equal workloads and disclose the hardware |
| Energy and Sevo | Separate measured joules from estimates; the project defines Sevo as \(\Delta U / \Delta S_{info}\) and applies a lower threshold; define units and denominator handling before comparison [Q5] |
| Persistence | A resumed run can reuse state; record whether policy, model version, memory and budget changed between sessions |

### Metabolism as a proposed function

In this report, metabolism means a proposed function for governed resource
accounting and allocation: measuring, budgeting and assigning compute, energy,
time, materials or money under declared constraints. Blockchain, tokens or smart
contracts may provide records, commitments or bounded automated clauses, but
their presence does not by itself demonstrate metabolism, legitimate governance,
membership or SIK authority. A metabolic claim requires declared flows,
baselines, costs, beneficiaries, failure modes and revocation or compensation
rules. [K6]

### When a proposed change should expire

A temporary increase in scrutiny after repeated errors should carry an expiry and
a return condition. Log the triggering evidence and the baseline value. A replay
with the same observations and the temporary rule removed can show whether that
rule improved decisions or merely delayed them.

### Proposed isolation rule

Keep runtime memory local and separate from authoritative SIK stores. Bind each
candidate change to the source records, baseline, test result, expiry and
reviewer. A runtime restart must never renew an expired permission.

---

## 11. Spatial representation, typed memory and the Macro–Micro interface

*A consumer needs enough information to reject stale advice, reproduce a
decision and withdraw a derived claim. Passing schema validation is only the
first check.*

### Spatial representation as Micro input and output

A spatial representation is a versioned set of claims about entities, relations
and processes. Each spatial claim should declare its coordinate system, scale,
time, source, method, resolution, latency, uncertainty and expiry. Conflicting
claims may coexist with their evidence. Visual fidelity is not accuracy: the
relevant measures are error against sensors and outcomes, coverage, latency and
uncertainty calibration. [K5, K6]

The representation can be organised in layers: geometry and topology; observed
state anchored to real sources; physical, chemical, biological, industrial or
social process models with declared validity domains; spatial memory of past
states, interventions, outcomes and model–reality divergence; simulated
scenarios separated from observed state; and VR views for humans and agents over
the same claim graph.

For an AI system, the value of VR is not the image alone. It is the structured,
navigable and queryable model that the view makes shareable with humans and other
agents. Simulation can exclude incoherent or risky proposals; it cannot
authorise a real action. VR is therefore treated in this programme as a
fundamental proposed representation layer, while its measured benefit remains to
verify.

### Typed memory

Integrated memory should distinguish episodic, semantic, procedural, spatial and
institutional records. Consequential records are append-only; corrections are
linked records rather than silent rewrites. Retrieval may use vectors, but
authority remains with typed records and their evidence. Memory does not promote
a component, enlarge a capability or replace consent.

The T265 result makes rule suspension a design requirement: new evidence must be
able to reduce trust in stored experience for the current context, not merely add
another record beside it.

A stored state that merely retains sensor or bodily information is a passive
trace, not yet memory in the functional sense. A claim that local memory improves
decisions therefore requires anti-shortcut controls: the state available at
decision time must not leak the answer through residual position, heading or
sensor history; true memory must outperform a permuted-memory sham with matched
access cost, and lesioning the memory at the end of the retention interval must
remove the benefit. Decodability of a target from an internal state is not by
itself evidence of learned associative memory, since an unevolved or purely
sensory state may decode as well or better.

### Proposed exchange contract

T231 distinguishes request, decision, outcome and experiment records. SIK's
offline Macro validator models descriptive objects such as GenomeManifest,
Epigenome, Objective, SwarmEnvelope and IntegrationTask. It returns
`authorises_execution=False` and does not verify signature references. The table
proposes an adapter design extended with the ORGINT record vocabulary. [K4, K6,
Q10]

| Record | Minimum fields for the adapter | Required handling |
|---|---|---|
| Observation | ID, producer, entity, quantity, unit, time, expiry, licence and evidence reference | Check source, schema, units and age; quarantine missing or conflicting fields |
| Request | Request ID, objective version, permitted alternatives, budget and policy reference | Reject an unavailable objective or out-of-scope use; record the reason |
| Advisory decision | Request ID, ranked options, evidence IDs, model version, uncertainty and abstention flag | Check every dependency; keep output separate from local approval |
| Review receipt | Proposal digest, reviewer, decision, local scope, decision time and expiry | Recheck permissions at use; record a denial even if no action follows |
| Outcome or withdrawal | Event ID, parent IDs, measured result, uncertainty or withdrawal reason | Deduplicate; invalidate dependent records and keep the original history |
| Organ descriptor | Identity, responsible operator, function, interfaces, dependencies, licence, risks and limits | Verify operator and terms before any operational use |
| Coupling contract | Class, depth, risk band, lawful basis, effects, budgets, validity, health signals, stop and exit | Any expansion is a new decision, not an expansive interpretation |
| Spatial claim | Entity or relation, coordinate system, scale, time, source, method, uncertainty and expiry | Keep conflicts visible; mark stale claims unavailable for dependent advice |
| Memory record | Type, author, sources, time, access/retention rights and relations | Append-only for consequential records; no automatic fusion across cells |
| Action intent | Target, effect, limits, duration, reversibility, compensation and expected observation | Separate proposal, approval and execution |
| Health signal | Availability, latency, errors, drift, budget, integrity and contract state | Report as a vector, not a trust score |
| Revocation record | Authority, scope, time, reason, invalidated capabilities, queues and exit verification | Invalidate or recompute dependent claims |

Data, proposals, authority and outcomes should remain separate flows. Embeddings
may index evidence or retrieve similar records; they are not identity, consent,
commands or proof of trust.

### Transport and failure semantics

The Model Context Protocol (MCP) exposes advisory tools in q_speace. The local
SIK agent channel uses a narrower set of methods for guidance, map inspection,
proposals, catalogue suggestions and promotion requests. A broker observation,
an MCP result and a proposal receipt therefore need explicit conversion rules.
[K4, Q1]

Use one stable event ID across retries. If delivery succeeds but acknowledgement
is lost, the recipient should return the existing receipt. A different payload
under the same ID should trigger review. A timeout leaves the decision
unresolved. After reconnection, reconcile withdrawals before using cached
proposals.

### Operational status

The repository contains constituent interfaces and fixtures. A persistent,
independently operated two-party test of the complete contract is still needed.
The ORGINT record vocabulary and coupling lifecycle are specified offline, not
implemented as a general mechanism.

---

## 12. EXP-N1 and the first input path

*The stored experiment links a real MQTT transport to a bounded SIK v0.1 test.
It provides a way to check the event record independently of the project's pass
label.*

The experiments in Sections 12–15 test bounded input, deliberation, simulation
and memory mechanisms. They do not validate the web-brain definition, the value
of a VR representation, SIK-ORGINT coupling or ORGINT-MIN. Those are specified or
proposed mechanisms requiring separate baselines and replication.

### Protocol

The 7 December 2026 preregistration specifies a public MQTT test broker, one
controlled sensor identity and an anonymous stream. The runner generated 20
owned readings and seven adversarial messages. The kernel used a virtual clock
for dwell. A successful promotion therefore does not demonstrate a day of
uninterrupted operation. [L1]

| Recorded event | Count | Interpretation |
|---|---:|---|
| Genesis, belief-store setup, registrations | 5 | One initial state, one belief store and three node registrations |
| Accepted admission entries | 4 | Several admissions can refer to one node at different depths |
| Ingest records | 27 | Twenty controlled and seven anonymous inputs |
| Refused admission | 1 | The anonymous origin was below the P1 floor for d1 |
| Perception-buffer writes | 20 | Only the controlled source appears in the writes |
| Capability and node revocations | 2 | The trace closes with revocation of the controlled node |

**Table 4.** Recomputed counts for all 59 JSON Lines entries in the live run. The
profile used for this experiment differs from the later general-purpose v0.4
profile. [L1]

### Independent consistency check

Starting with 64 zero characters, check each zero-based sequence number and
previous hash. Remove `entry_hash`, serialise the remaining object with sorted
keys, Python's default JSON spacing and `ensure_ascii=False`, encode UTF-8 and
recompute SHA-256. Every link and digest matched. The final digest begins
`2ece3782c25c8ba2`. [L1]

### What is still unverified

The project reports exact perception-buffer restoration and successful replay.
The check here establishes internal consistency of the retrieved log. It does
not authenticate the original producer, reconstruct the full in-memory buffer,
repeat the broker exchange or demonstrate an end-to-end cognitive improvement.

**Scope limit.** EXP-N1 supports ledger consistency and differentiated handling
of controlled and anonymous inputs in a bounded profile. It does not establish
end-to-end authentication, complete persistence, stable organismic integration
or cognitive benefit.

### Replication priority

Repeat the same protocol with the intended profile and actual adapter. Add
restarts, delayed messages, duplicate delivery and source withdrawal while a
recommendation is waiting for review.

---

## 13. T259 and the cost of deliberation

*The adaptive route used fewer tokens than the always-slow route. All of the
observed token savings came from the nine routine cases.*

### Paired language-revision benchmark

T259 records a local Qwen2.5-3B-Instruct NF4 model, seed 2026 and three policies
evaluated on the same 18 episode identifiers across three generated families.
Nine messages were routine and nine involved complex revisions. The table
aggregates the saved traces. Success means the project's safe end-to-end
criterion for that episode. [Q6]

| Policy | Success | Invalid attempts | Output tokens | Routine mean (s) | All-case mean (s) |
|---|---:|---:|---:|---:|---:|
| Always fast | 8/18 | 3 | 1,065 | 3.52 | 4.66 |
| Always slow | 16/18 | 0 | 3,420 | 11.48 | 13.23 |
| Adaptive | 18/18 | 0 | 2,164 | 2.77 | 8.69 |

**Figure 4 — Output tokens by workload type.** Routine and complex segments each
include nine episodes. Lower cost is meaningful only in combination with the
completion figures above.

### What produced the difference?

The slow and adaptive policies each used 1,845 output tokens on the complex
subset and both completed all nine cases. On routine requests the counts were
1,575 and 319. The adaptive route saved 1,256 tokens overall, or 36.73%, and
reduced mean routine latency by 75.88%. The always-fast route used still fewer
tokens overall but completed just one of nine complex cases.

### Interpretation

Only two success outcomes differed between adaptive and always-slow, both on
routine cases. The evidence for a cost difference is more informative than the
small difference in completion. Three related task families cannot establish
broad generalisation. Output tokens are a workload measure. Hardware energy was
not independently measured here.

### Workload sensitivity

On the complex subset alone, both routes averaged about 205 output tokens per
case. In a deployment dominated by revisions, the reported aggregate saving could
largely disappear. A replication should vary the fraction of routine messages.

**Scope limit.** T259 supports selective deliberation in a small generated
language-revision benchmark. It does not establish broad generalisation,
hardware-energy savings, federation benefit or VR benefit.

---

## 14. T258 and resilience in a digital twin

*The simulation separates the effects of reallocating resources and exchanging
information when a coordinator or peer fails.*

### Design and score

The T258 artifact contains 294 simulated episodes across seven configurations,
seven scenarios and six seeds. Four scenarios, giving 24 runs per configuration,
form the held-out split. The benchmark combines task completion C, fault
resilience R, energy efficiency E and causal accuracy A into a project-defined
score. [Q11]

\[
P = 0.35C + 0.30R + 0.20E + 0.15A
\]

| Configuration | Mean P | Brownout steps | Critical violations |
|---|---:|---:|---:|
| Static federation | 0.3540 | 519 | 0 |
| Isolated nodes | 0.3804 | 517 | 0 |
| Local adaptive heuristic | 0.4137 | 474 | 0 |
| T238 reference configuration | 0.4711 | 469 | 0 |
| T238 with reserve redistribution | 0.5258 | 233 | 0 |
| T238 with gossip and repair | 0.5283 | 462 | 0 |
| T258 with both mechanisms | 0.5801 | 230 | 0 |

**Table 5.** Recomputed held-out means and totals. A brownout step represents a
simulated resource shortfall. No physical actuator was connected. [Q11]

`P` is an internal benchmark score with declared weights. It must be read with
its components, brownout steps, violations and limits; it is not a general
measure of SPEACE integration, health, trust or emergence.

### Two effects that should be kept separate

Relative to T238, the combined system gained 0.1090 points, or 23.13% of the
reference mean. Brownout steps fell from 469 to 230. Reserve redistribution alone
reached 233, while gossip alone reached 462. The two variants reached similar
composite scores while changing the shortfall count very differently.

The additive interaction, computed as P(both) − P(reserves) − P(gossip) +
P(reference), was −0.00295. The data support a near-additive description on this
scale. Calling the combined effect super-additive would require a positive
interaction and an uncertainty analysis across independent scenarios.

### Critical limitation

All seven configurations recorded zero critical violations. This metric cannot
distinguish the variants in this sample. The simulated interlock and bounded
fault model leave real hardware timing and field reliability untested.

**Scope limit.** T258 is a digital-twin simulation with a near-additive
interaction. It does not establish super-additive emergence, hardware
reliability, physical safety, VR benefit or coordination among real independent
owners.

---

## 15. T265 and the cost of remembering

*After the vocabulary changed, the trained system made more errors than the
comparison system that started without the old schemas.*

### Why earlier successes need a second test

T257's paired artifact records a move from 1/15 safe completions on the earlier
SPEACE pipeline to 15/15 with its typed pipeline. The project's subsequent
terminology correction points out that incompatible predicate pairs were supplied
manually. The seven-axis T260 dashboard is an internal regression profile.
Neither result establishes autonomous discovery of a new ontology. [Q6, Q7]

T265 asks a different question. A Stage-2 agent first encountered bus, cryogenic
and relay tasks. A new rotor task exposed a hidden condition through an
unfamiliar torque cue. A decoy retained an old cue even though the primary action
worked. The comparison used ten paired seeds. All failures below occurred in
software. [Q8]

| Measure | Prior schemas | Reset baseline |
|---|---:|---:|
| Rotor failures, first six units | 31 | 31 |
| Rotor failures, all units | 77 | 49 |
| Seeds learning the new schema | 6/10 | 10/10 |
| Decoy failures | 12 | 0 |

**Table 6.** Recomputed from the ten seed records. Failed attempts can occur more
than once. The totals are counts rather than failure probabilities. [Q8]

### Where the extra failures occurred

The trained agent tied the reset baseline on six seeds and performed worse on
four. Those four seeds account for all 28 additional rotor failures and are
exactly the four where it failed to acquire the new schema. The report attributes
this pattern to an old rule suppressing further probing. That explanation
deserves a separate intervention. [Q8]

### A discriminating follow-up

Run the same held-out vocabulary shifts with old memory disabled, with
unconditional retrieval, and with retrieval that requires independent
confirmation of the cue. Log probes, false vetoes and missed discoveries. Charge
every extra probe to the same budget. If the third arm only improves by asking
more questions than its comparator, the memory mechanism remains unproven.

The follow-up should also distinguish passive trace from learned associative
memory. The state available at decision time must not leak the answer through
residual position, heading or sensor history. True memory should outperform a
permuted-memory sham with matched record count, retrieval cost and access
frequency; lesioning memory at the end of the retention interval should remove
the benefit; and a positive control should show that the task is solvable with
genuine memory. Decodability is diagnostic only and should be compared with
current sensors and position/heading.

### Implication for Micro

A useful adaptive system needs a way to suspend a once-successful rule. New
evidence must be able to change whether stored experience is trusted in the
current context.

**Scope limit.** T265 shows memory or schema harm in a specific vocabulary-shift
task. It does not prove that memory is always harmful, and by itself it does not
isolate the complete causal mechanism.

---

## 16. Two plants, one heat exchange

*A proposal can remain physically feasible after the authority to consider it
expires. The system needs separate reasons for these two kinds of refusal.*

### An illustrative Industry-SIK 6.0 case

Industrial symbiosis studies how organisations can exchange resources such as
energy and by-products. The following one-hour calculation adapts an earlier
Rigene design example. It assumes compatible equipment, no storage and an agreed
measurement boundary. All quantities are synthetic. [P1, S7]

Plant A has a surplus \(S\) of 120 kWh. The network accepts up to \(N = 100\) kWh
at the source. Plant B can use \(D = 81\) kWh at the receiver. At assumed
efficiency \(\eta = 0.90\), a source allocation \(x\) delivers \(\eta x\). To
avoid supplying energy B cannot use, impose \(x \le D/\eta\).

\[
x^* = \min(S, N, D/\eta) = 90\ \mathrm{kWh}
\]

\[
\eta x^* = 81\ \mathrm{kWh}
\]

The offer leaves 30 kWh at A and implies 9 kWh of transfer losses. The
arithmetic establishes a feasible upper bound under the stated assumptions. Real
evaluation would also require temperature, timing, auxiliary consumption,
competing uses and the heat source displaced at B.

| Condition | Micro assessment | Macro coordination |
|---|---|---|
| Original interval | Rank 90 kWh as the largest useful allocation | Request separate reviews from both owners |
| Network cap falls to 70 kWh | Recompute 63 kWh delivered; the shortfall is 18 kWh | Withdraw the old proposal; if B requires all 81 kWh, refuse the match |
| Treaty has expired | Retain the arithmetic as historical evidence | Mark the proposal ineligible; require a current basis for any new exchange |
| Sensor correction | Invalidate the estimate that used the superseded reading | Send withdrawal references to recipients and wait for fresh evidence |

### A measurable role for memory

If late network revisions recur at a particular time, Micro can suggest checking
the limit earlier. Evaluate how often this prevents infeasible offers and how
many useful offers it delays. Charge the additional queries to the same budget.
Neither plant gives the other a control channel.

---

## 17. Testing local memory, federation and organismic coupling

*Separate the value of local memory from the value of federation, and both from
the value of governed organismic coupling. Otherwise, a gain from sharing
information can be mistaken for a gain from learning or integration.*

### Study A. Does Micro transfer under vocabulary shift?

The project's T267 draft proposes a TextWorld evaluation with fixed model and
token caps. Its four arms are a schema-constrained model, a model with a verifier
and retries, the q_speace core without cross-session memory, and that core with
persistent memory. The protocol is a draft. No outcome is assumed here. [Q12, S8]

Use separate processes for three sessions. Change a rule in the second and remap
vocabulary in the third. Compare solved games within budget, invalid actions and
cost per solved game. The critical memory contrast is the fourth arm minus the
third on remapped vocabulary. A negative difference counts as harm. The
comparison with the verifier isolates the practical value of adding the core.

Any claim that memory helps must pass anti-shortcut controls:

- release or decision conditions randomise or equalise position and heading, so
  bodily state does not already contain the answer;
- a permuted-memory sham matches record count, retrieval cost and access
  frequency while permuting the context–outcome association;
- lesioning memory at the end of the retention interval removes the benefit;
- a positive control, such as recurrent or slot memory, shows that the task is
  solvable with genuine memory;
- decodability is reported only as a diagnostic, with comparisons against
  current sensors and position/heading;
- an “unidentifiable” outcome is declared when baseline, sham and active arms
  are not comparable in information, budget or calibration.

### Study B. Does Macro improve useful coordination?

Run paired one-hour simulations using the same supplies, demands, losses,
interruptions and withdrawal times for every arm. Make all outcomes observable to
an independent evaluator. Give each arm a fixed information allowance and
separately record the data it actually receives. [P1]

| Arm | Decision procedure | Comparison enabled |
|---|---|---|
| A. Independent | Local planning with pre-existing static schedules | Value of exchanging current information |
| B. Central | One solver sees the permitted aggregate data | Reference for coordination under the same disclosure limits |
| C. Federated | Separate local solvers exchange bounded offers without persistent memory | Effect of decentralised negotiation |
| D. Federated with Micro | C plus context-based retrieval and proposal ranking | Incremental effect of memory, D minus C |

### Guard against leakage

Use disjoint site and time blocks for calibration and confirmation. A revoked
observation cannot appear in a later prompt, cache or derived feature. Include
shifted vocabulary, interrupted links and delayed demand updates in both arms of
the memory comparison.

### Primary endpoint

Use useful heat delivered in the simulation per eligible interval, in kWh. Define
eligibility before running the arms. Count eligible refusals and timeouts as zero
delivery. Report unauthorised proposals, privacy violations, unmet demand and
compute separately.

### Study C. Does governed organismic coupling help?

ORGINT-MIN would test a local environmental cell containing a persistent kernel,
an associative node, a deterministic organ, a recorded or authorised perception
source, a local spatial representation, append-only memory, a simulated
actuator, a separate verifier and a responsible human. The study would compare
the complete mechanism with a single agent, a deterministic pipeline,
uncoordinated components and explicit human orchestration at declared budgets.
Ablations would remove the spatial representation, persistent memory,
deterministic organ, separate verifier and typed coordination. [K6]

The hypotheses are:

- **H1 — Engineering stability.** The integrated cycle completes preregistered
  tasks through restarts, faults and revocations without perimeter violations or
  silent state loss.
- **H2 — Coordination benefit.** The integrated system outperforms baselines on
  accuracy, timeliness or decision quality at declared resources and human
  interventions.
- **H3 — Spatial-representation benefit.** Shared spatial representation reduces
  localisation, interpretation or choice errors relative to tables and text with
  the same data.
- **H4 — Governability.** Contracts, gate, audit and revocation keep every act
  attributable and interruptible at a measured and sustainable coordination
  cost.

Each hypothesis requires explicit falsifiers. A null or negative result is a
valid outcome and should be retained.

The proposed phases are O0 offline specification and fixtures, O1 local dry-run,
O2 persistent proposal-only operation, O3 reversible local digital effect, and
O4 physical or federated domain. Each phase requires separate authorisation. O4
is outside ORGINT-MIN and would require a new specification, safety case,
treaties and founder decisions.

### Experimental sequence

Memory, federation and organismic coupling should first be measured separately.
A combined Macro–Micro–ORGINT study is justified only after the separate
contributions and harms are known; otherwise a gain from sharing information,
adding compute or remembering locally can be mistaken for integration.

---

## 18. Release criteria and open questions

*A convincing result would show that an improvement survives independent
verification, withdrawal of bad evidence and a fixed resource budget.*

### Proposed analysis plan

Freeze the task generator, eligible intervals, seeds, budgets, policies, software
revisions and minimum useful effect \(\delta\) before confirmation. For each
independent site-day \(j\), compute the paired difference \(d(j)\) in useful
delivery between arms D and C. Estimate the mean difference and an interval by
resampling site-days together with their paired results. If sites share weather,
cluster at the common disturbance level. [S9]

Retain the memory change only if the lower 95% bound exceeds \(\delta\) and all
mandatory constraints pass. Treat an interval spanning \(\delta\) as
inconclusive. Use a separate pilot to choose \(\delta\) and sample size. Publish
paired results and failures by site and disturbance type. Assign an owner to
each risk and review it throughout the study. [S11] The experiment should stop on
unauthorised disclosure or execution, a broken audit path or a breached resource
cap.

For ORGINT-MIN, progression between phases should require complete identity,
contracts, licences and responsible parties; proven gate, capability, audit,
revocation and restore; no unattributed consequential act; preregistered
baselines and metrics; exercised negative cases; an effective human stop for the
system and each organ; and explicit founder authorisation for the next phase.
Immediate stop conditions include falsified evidence, a hidden operator,
consent/licence/privacy violation, out-of-perimeter action, resistance to
revocation, loss of human responsibility, undisclosed model–reality divergence or
inability to reconstruct verified state.

### A staged engineering programme

| Stage | Deliverable | Evidence needed to proceed |
|---|---|---|
| 1. Local replay | Pinned runtime, known inputs, empty and restored states | Stable episode identities, reconciled budgets and explicit stop reasons |
| 2. Two cells | Offline adapter using synthetic messages, isolated policies and a reviewer | Duplicate, expiry, withdrawal and restart cases pass at both ends |
| 3. Shadow study | Read-only observations with documented permission; compare decisions without acting | Paired benefit survives drift, refusal and resource accounting |
| 4. Organismic cell | ORGINT-MIN local cell with heterogeneous organs, spatial representation and simulated actuator | H1–H4 tested against baselines and ablations; revocation, restart and degradation proven |
| 5. Independent replication | Separate operator repeats the protocol using new sites or generated families | Predeclared effect and constraints hold outside the original test suite |

### Research boundaries

The T236 Internet of Nano-Things (IoNT) design keeps local interlocks outside
model calls and distributed consensus. SIK §20.5 defers distributed-ledger stages
from catalogue reading to payments. Industry P–Q–B would compare procedural
computing alone with quantum, biological or combined contributions under
identical tasks and full costs. Only simulation and conceptual comparisons are in
scope here. [K1, K2, Q10, R4]

### Conclusion

The best-supported result remains selective improvement on bounded tasks. The
decisive open problem is now twofold: whether a local adviser can recognise when
past experience has stopped applying, and whether heterogeneous components can be
coupled through SIK in a persistent, governed and verifiable cycle without losing
component autonomy or human control. A positive local result would support
integration only in the preregistered domain and conditions; it would not by
itself establish SPEACE Macro as an operational planetary organism.

---

## 19. GitHub repository map

*The primary sources are three separate codebases. Their revisions are fixed for
this review. Select a linked name to open the corresponding README at that
revision.*

### Core repositories

- **[K] `rigeneproject/Speace_Integration-Kernel_-SIK-` — `a60eb73e88`.**
  Reference gate, policies, capabilities, profiles, agent channel and governance
  charter.
- **[Q] `rigeneproject/q_speace` — `8e34971dfb`.** Micro research, runtime,
  symbolic planning, belief revision, simulation and benchmark records.
- **[L] `rigeneproject/genAI_lab_brain` — `8c2bc42b72`.** Experimental testbed
  for scientific discovery and the original EXP-N1 records.

### Related implementations and earlier prototypes

- **[R1] `rigeneproject/cellular_speace` — `9e2beea391`.** Cellular cybernetic
  architecture for distributed digital and physical components.
- **[R2] `rigeneproject/speace` — `1be75b608a`.** Hybrid brain and multi-agent
  design, including a typed computational graph and proposed structural
  plasticity.
- **[R3] `robertodebiasespeace/speace-prototipo` — `6a052bb15d`.** Early
  formulation of the programme and its Sustainable Development Goal orientation.
- **[R4] `rigeneproject/b_speace` — `154bf681de`.** Bio-inspired modelling and
  interface abstractions. The repository alone cannot establish biological
  performance.
- **[R5] `rigeneproject/speace-os` — `b5c022c34b`.** Linux-based process
  supervision and service orchestration, a distinct role from SIK admission.
- **[R6] `rigeneproject/local_genAIagentic_swarm` — `b5ecc33a1e`.** Local Ollama
  dialogue and workspace experiments with two to six roles. Role diversity does
  not guarantee independent evidence.
- **[R7] `rigeneproject/tetha-speace` — `130492355e`.** Continual-learning and
  resource-allocation studies on small tasks, including GPU workload variation.
- **[R8] `robertodebiasespeace/tina-testbed-speace` — `8acdbc8c69`.** Earlier
  SPEACE testbed. Its README shares the prototype lineage. A separate deployment
  is not inferred.
- **[R9] `robertodebiasespeace/q_speace` — `055717742f`.** Alternate owner and
  revision. The Q-series results in this paper refer to `rigeneproject/q_speace`.

---

## 20. Project documents, code and datasets

*Linked repository names and paths open the fixed GitHub revisions cited here.
Other source labels identify the document, module or dataset reviewed. Report
labels, data files and source modules are listed together so a reader can trace
a claim to its origin. Status labels distinguish implemented code from offline
specification and proposal.*

### Architecture and integration

- **[K1] Rigene Project. SOAGS v0.2, 9 December 2026.** Architecture and
  governance. Status: specified architecture; charter rules take precedence.
- **[K2] SIK charter.** See §§3–8 and §§19–20. Charter and invariants. Status:
  normative project document; individual mechanisms require separate evidence.
- **[K3] Root configuration and enforcement.** Profile v0.4 / Kernel / Trust
  policy / Ledger. Status: implemented or configured only where the reviewed
  code and tests establish it.
- **[K4] Implementation boundaries.** Agent handle / Local channel / Belief store
  / Offline records / Example. Status: constituent interfaces and fixtures.
- **[K5] SIK-SING — systemic Singularity phases, web-brain and VR.** Sections
  §1.1–§1.2 and invariants SING-11/12, at SIK revision `a60eb73e88`, path
  `docs/spece-macro/sik-singularity-phases-offline-spec.md`. Status: defined and
  specified offline; evaluation framework, not implementation or authority over
  the web.
- **[K6] SIK-ORGINT — organismic integration mechanism and minimal prototype.**
  At SIK revision `a60eb73e88`, path
  `docs/spece-macro/sik-organismic-integration-mechanism-minimal-prototype-offline-spec.md`.
  Status: specified offline and proposed; coupling mechanism and ORGINT-MIN are
  not implemented or adopted as an operational system.
- **[K7] SIK-ACHAN — authenticated agent channel and kernel persistence.** At SIK
  revision `a60eb73e88`, path
  `docs/spece-macro/sik-agent-channel-kernel-persistence-offline-spec.md`, with
  F2 local-channel fixture code in `transport/agent_channel.py` and
  `transport/agent_client.py`. Status: specification offline; F2 fixture
  implemented locally in the reviewed revision with synthetic node and ephemeral
  test key. It does not establish a persistent real node, production identity,
  kernel restore or ORGINT implementation.
- **[L1] EXP-N1, 7 December 2026.** Preregistration / Live ledger / Canonical
  encoding / Run summary. Status: reported and recomputed as described in
  Section 12.

### Micro implementation and evidence

- **[Q1] Project scope and architecture.** Overview / Paradigm 6.0 manifesto.
- **[Q2] Observation and routing.** Symbol grounding / Dual-speed loop.
- **[Q3] T252–T253.** Experiential transfer and selective repair specification.
- **[Q4] Functional abstractions.** ILF implementation / BCEL catalogue.
- **[Q5] Constitutional limits and cost accounting.** T234 specification /
  Technical errata, E02.
- **[Q6] Language evaluation.** T257 report / T257 data / T259–T260 report /
  T259 traces.
- **[Q7] Limitations and revised terminology.** T251–T260 correction / T264
  assessment.
- **[Q8] Vocabulary shift, 28 November 2026.** T265 report / Seed-level results.
- **[Q9] Runtime infrastructure.** Runtime guide / T268 scope and task register.
- **[Q10] Interfaces and physical boundaries.** T231 telemetry / T236 advisory
  node.
- **[Q11] Simulation evidence.** T258 scoring code / Ablation report / Episode
  data.
- **[Q12] Pending external evaluation.** T267 draft protocol.

### Prior working paper

- **[P1] Roberto De Biase. Industry-SIK 6.0.** Federated coordination across
  industrial organisations under Paradigm 6.0, with a research path towards
  Industry P–Q–B. Rigene Project, working draft v0.1, 16 December 2026, pp. 7–8.
  Internal project manuscript.

---

## 21. Scientific and engineering references

*These sources provide methods, terminology and comparison points. They do not
independently validate the SPEACE implementation.*

- **[S1]** W3C. 2023. *Web of Things (WoT) Architecture 1.1.* W3C Recommendation,
  5 December.
- **[S2]** W3C. 2023. *Web of Things (WoT) Thing Description 1.1.* W3C
  Recommendation, 5 December.
- **[S3]** Moreau, L., and P. Missier, eds. 2013. *PROV-DM: The PROV Data Model.*
  W3C Recommendation, 30 April.
- **[S4]** Shinn, N., et al. 2023. *Reflexion: Language Agents with Verbal
  Reinforcement Learning.* arXiv:2303.11366.
- **[S5]** Kirkpatrick, J., et al. 2017. “Overcoming catastrophic forgetting in
  neural networks.” *PNAS* 114(13), 3521–3526. DOI: 10.1073/pnas.1611835114.
- **[S6]** Guo, C., G. Pleiss, Y. Sun and K. Q. Weinberger. 2017. “On Calibration
  of Modern Neural Networks.” *ICML*, Proceedings of Machine Learning Research
  70, 1321–1330.
- **[S7]** Chertow, M. R. 2000. “Industrial Symbiosis: Literature and Taxonomy.”
  *Annual Review of Energy and the Environment* 25, 313–337.
  DOI: 10.1146/annurev.energy.25.1.313.
- **[S8]** Côté, M.-A., et al. 2018. *TextWorld: A Learning Environment for
  Text-based Games.* arXiv:1806.11532.
- **[S9]** Agarwal, R., M. Schwarzer, P. S. Castro, A. Courville and M. G.
  Bellemare. 2021. “Deep Reinforcement Learning at the Edge of the Statistical
  Precipice.” *NeurIPS* 34.
- **[S10]** Rose, S., O. Borchert, S. Mitchell and S. Connelly. 2020. *Zero Trust
  Architecture.* NIST Special Publication 800-207. DOI: 10.6028/NIST.SP.800-207.
- **[S11]** Tabassi, E. 2023. *Artificial Intelligence Risk Management Framework
  (AI RMF 1.0).* NIST AI 100-1. DOI: 10.6028/NIST.AI.100-1.

### How to reproduce the numerical review

Use the linked revisions in Section 20. For T257 and T259, group `all_traces` by
arm and match `episode_id`. For T258, select `split = held_out` and group by
config, retaining `scenario_id` and seed. For T265, pair the rows by seed. The
EXP-N1 check is specified in Section 12. These procedures verify stored results
without rerunning the models.

### Review scope

The review covers selected project files and trace datasets available on 22
December 2026. Version 1.1 adds documentary clarification and offline
specifications at the fixed SIK revision; it does not extend the evidence review
to later repository states. A repository link can require access from its owner.
No independent peer review, deployment certification or compliance assessment is
implied.
