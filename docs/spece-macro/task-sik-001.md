# Task SIK-001 — sensory-to-cognitive assembly proposal

**Status:** proposed safe replacement for an unbounded IoT-mapping task.
**Role:** `speace-catalogue-scout`, maximum depth `d2`.

## Objective

Identify one evidence-backed integration task between the sensory and
cognitive systems without contacting devices or inventing benefits.

## Allowed sources

- The four catalogues registered in `speace-cell-v0.4`, using only their
  predefined queries and the daily one-attempt rule.
- Official operator documentation for a possible new catalogue, read as data.
- Existing SIK reports, ledgers and summaries already produced by authorised
  runs.

## Forbidden

- Searching for reachable devices, endpoints, cameras or exposed services.
- Shodan/Censys-style indexes, scans, probes, credentials or API keys.
- Direct device contact or active connection attempts.
- Publishing device endpoints, precise private locations or personal data.
- Invented ROI, energy savings, fitness gains or connection counts.
- Commit or merge without founder review; delivery is a proposal PR.

## Naples rule

Naples is not a registered SIK catalogue. A Naples source may be proposed only
as a catalogue candidate after verifying, from the operator's official pages:

1. operator identity and accountable contact;
2. declared-open licence/terms and attribution;
3. catalogue-level API, not individual device endpoints;
4. schema, update cadence, rate limits and privacy properties;
5. parser feasibility and personal-data flags;
6. snapshot of licence/terms.

Until founder adoption, parser and a new root profile exist, do not query the
candidate operationally and do not add it to daily search.

## Output

One integration-task proposal containing:

- source and target organism systems;
- problem and affected parties;
- lawful basis, licence/consent and accountable person;
- interface and data minimisation;
- baseline, expected effect, uncertainty and trade-offs;
- risk band, stop rule, rollback/exit and review date;
- SOP `ANNOUNCE/REQUEST/PROVIDE` fixtures using synthetic or already
  authorised catalogue metadata;
- explicit statement of what was not verified.

Success is one auditable proposal, not 100 devices or ten connections.
