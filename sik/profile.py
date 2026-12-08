"""Kernel profiles: the portable unit from which each SPEACE instance is built (charter §14.4; SIK-I10).

Design alias (non-normative, §11): the *cellula fondamentale* of SPEACE. A profile packs the body
schema, trust policy and discovery allow-list into one hashable record. Sibling projects such as
`q_speace` take an adapted copy with `derive`, which accepts only changes that make the copy
**stricter** than its parent (higher thresholds, later promotion, fewer actions, fewer catalogues).
Loosening needs a new root profile, released by the founder.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .canonical import sha256_canonical

from .crypto import envelope, verify_root
from .kernel import Kernel
from .policy import Cell, TrustPolicy
from .types import Function, Provenance, SelfRecord


class ProfileError(ValueError):
    """A derived profile tried to loosen its parent (SIK-I10)."""


def policy_to_dict(p: TrustPolicy) -> Dict[str, Any]:
    return {
        "base_trust": {k.name: v for k, v in sorted(p.base_trust.items())},
        "matrix": {f"{f.value}:{d}": {"theta": c.theta, "min_provenance": c.min_provenance.name, "actions": list(c.actions)}
                   for (f, d), c in sorted(p.matrix.items(), key=lambda kv: (kv[0][0].value, kv[0][1]))},
        "dwell": {str(k): v for k, v in sorted(p.dwell.items())},
        "unattested_factor": p.unattested_factor,
        "anomaly_decay": p.anomaly_decay,
        "capability_ttl": p.capability_ttl,
        **({"anomaly_window": p.anomaly_window} if p.anomaly_window is not None else {}),
    }


def policy_from_dict(d: Dict[str, Any]) -> TrustPolicy:
    matrix = {}
    for key, c in d["matrix"].items():
        f, depth = key.rsplit(":", 1)
        matrix[(Function(f), int(depth))] = Cell(c["theta"], Provenance[c["min_provenance"]], tuple(c["actions"]))
    return TrustPolicy(
        base_trust={Provenance[k]: v for k, v in d["base_trust"].items()}, matrix=matrix,
        dwell={int(k): v for k, v in d["dwell"].items()}, unattested_factor=d["unattested_factor"],
        anomaly_decay=d["anomaly_decay"], capability_ttl=d["capability_ttl"],
        anomaly_window=d.get("anomaly_window"),
    )


@dataclass(frozen=True)
class KernelProfile:
    profile_id: str
    system_id: str
    body_schema: Dict[str, Dict[str, int]]
    policy: TrustPolicy = field(default_factory=TrustPolicy)
    catalogs: Tuple[str, ...] = ()
    max_proposals: int = 10
    parent_sha256: Optional[str] = None

    def canonical(self) -> Dict[str, Any]:
        return {
            "profile_id": self.profile_id, "system_id": self.system_id, "body_schema": self.body_schema,
            "policy": policy_to_dict(self.policy), "policy_hash": self.policy.policy_hash(),
            "catalogs": sorted(self.catalogs), "max_proposals": self.max_proposals,
            "parent_sha256": self.parent_sha256,
        }

    def sha256(self) -> str:
        return sha256_canonical(self.canonical())

    def self_record(self, version: int = 1) -> SelfRecord:
        return SelfRecord(self.system_id, version, self.body_schema, self.policy.policy_hash())

    def build_kernel(self, root_key: bytes, *, ledger_path: Optional[Path] = None,
                     kernel_secret: Optional[bytes] = None, now: int = 0) -> Kernel:
        k = Kernel(self.self_record(), root_key, self.policy, ledger_path=ledger_path, kernel_secret=kernel_secret, now=now)
        k.note("discovery_profile", {"profile_id": self.profile_id, "profile_sha256": self.sha256(),
                                     "parent_sha256": self.parent_sha256}, now)
        return k

    def derive(self, profile_id: str, system_id: str, **changes: Any) -> "KernelProfile":
        child = replace(self, profile_id=profile_id, system_id=system_id, parent_sha256=self.sha256(), **changes)
        problems = loosenings(self, child)
        if problems:
            raise ProfileError("SIK-I10: derived profile loosens its parent: " + "; ".join(problems))
        return child

    def signing_body(self) -> Dict[str, Any]:
        """What the founder signs to release this profile (audit F8)."""
        return envelope("profile_release", self.system_id, self.profile_id, {"profile_sha256": self.sha256()})

    def to_json(self, founder_signature: Optional[str] = None) -> str:
        extra = {"profile_sha256": self.sha256()}
        if founder_signature:
            extra["founder_signature"] = founder_signature
        return json.dumps(self.canonical() | extra, indent=2, sort_keys=True, ensure_ascii=False)

    @classmethod
    def from_json(cls, text: str, *, parent: Optional["KernelProfile"] = None, root: Any = None) -> "KernelProfile":
        """Load a profile. The content hash alone proves nothing (anyone can recompute it), so:

        - a derived profile (`parent_sha256` set) loads only together with its parent, and only if
          it still tightens that parent (SIK-I10 re-checked at load time);
        - with `root` given, the founder signature over `signing_body()` must verify.
        """
        d = json.loads(text)
        prof = cls(d["profile_id"], d["system_id"], d["body_schema"], policy_from_dict(d["policy"]),
                   tuple(d["catalogs"]), d["max_proposals"], d["parent_sha256"])
        if d.get("profile_sha256") and d["profile_sha256"] != prof.sha256():
            raise ProfileError("profile_sha256 does not match content")
        if prof.parent_sha256 is not None:
            if parent is None:
                raise ProfileError("derived profile: load it with its parent so SIK-I10 can be re-checked")
            if parent.sha256() != prof.parent_sha256:
                raise ProfileError("parent given is not the parent this profile names")
            problems = loosenings(parent, prof)
            if problems:
                raise ProfileError("SIK-I10: profile loosens its parent: " + "; ".join(problems))
        if root is not None and not verify_root(root, prof.signing_body(), d.get("founder_signature", "")):
            raise ProfileError("profile not signed by the founder root key")
        return prof


def loosenings(parent: KernelProfile, child: KernelProfile) -> List[str]:
    """Every way `child` is less strict than `parent`. Empty list means the child only tightens."""
    out: List[str] = []
    pp, cp = parent.policy, child.policy
    for prov, v in cp.base_trust.items():
        if v > pp.base_trust.get(prov, 0.0):
            out.append(f"base_trust[{prov.name}] raised")
    # A key the parent sets but the child omits falls back to a default (dwell 0, undefined trust):
    # omission counts as loosening (audit F8).
    for prov in pp.base_trust:
        if prov not in cp.base_trust:
            out.append(f"base_trust[{prov.name}] removed")
    for depth in pp.dwell:
        if depth not in cp.dwell:
            out.append(f"dwell[{depth}] removed")
    if cp.unattested_factor > pp.unattested_factor:
        out.append("unattested_factor raised")
    if cp.anomaly_decay > pp.anomaly_decay:
        out.append("anomaly_decay raised (anomalies forgotten faster)")
    if cp.capability_ttl > pp.capability_ttl:
        out.append("capability_ttl raised")
    # None means anomalies count forever, the strictest setting; a finite window forgets them.
    if cp.anomaly_window is not None and (pp.anomaly_window is None or cp.anomaly_window < pp.anomaly_window):
        out.append("anomaly_window shortened (anomalies forgotten sooner)")
    for depth, v in cp.dwell.items():
        if v < pp.dwell.get(depth, v):
            out.append(f"dwell[{depth}] shortened")
    for key, c in cp.matrix.items():
        pc = pp.matrix.get(key)
        name = f"{key[0].value}:{key[1]}"
        if pc is None:
            out.append(f"matrix cell {name} added")
            continue
        if c.theta < pc.theta:
            out.append(f"theta {name} lowered")
        if c.min_provenance < pc.min_provenance:
            out.append(f"min_provenance {name} lowered")
        if not set(c.actions) <= set(pc.actions):
            out.append(f"actions {name} widened")
    for f, lim in child.body_schema.items():
        plim = parent.body_schema.get(f)
        if plim is None:
            out.append(f"body_schema function {f} added")
            continue
        for k in ("max_depth", "max_nodes"):
            if lim.get(k, -1) > plim.get(k, -1):
                out.append(f"body_schema {f}.{k} raised")
    if not set(child.catalogs) <= set(parent.catalogs):
        out.append("catalogs added")
    if child.max_proposals > parent.max_proposals:
        out.append("max_proposals raised")
    return out


# Root profile for SPEACE instances (founder-released). Efferent stays at depth 0 until the
# open items of §13 (Ed25519, instance certificates, P3 + co-signature) are closed.
SPEACE_CELL_V0_1 = KernelProfile(
    profile_id="speace-cell-v0.1",
    system_id="speace",
    body_schema={
        Function.AFFERENT.value: {"max_depth": 1, "max_nodes": 32},
        Function.EFFERENT.value: {"max_depth": 0, "max_nodes": 4},
        Function.ASSOCIATIVE.value: {"max_depth": 2, "max_nodes": 4},
        Function.REGULATORY.value: {"max_depth": 0, "max_nodes": 4},
    },
    catalogs=("cat-opensensemap", "cat-sensor-community"),
)

# Root profile v0.2 (charter revision v0.2). A new root, not a derivation of v0.1: its finite
# anomaly window forgets anomalies after 30 days, which `derive` would refuse as a loosening.
SPEACE_CELL_V0_2 = replace(
    SPEACE_CELL_V0_1,
    profile_id="speace-cell-v0.2",
    policy=replace(SPEACE_CELL_V0_1.policy, anomaly_window=30 * 86_400),
)

# Root profile v0.3 (charter §18): v0.2 plus the Hamburg EV-charging catalogue. Adding a catalogue is
# a loosening (SIK-I10), so this is a new root; v0.2 and its hash are unchanged.
SPEACE_CELL_V0_3 = replace(
    SPEACE_CELL_V0_2,
    profile_id="speace-cell-v0.3",
    catalogs=SPEACE_CELL_V0_2.catalogs + ("cat-hamburg-e-charging",),
)

# Root profile v0.4: v0.3 plus Fintraffic road weather stations. New root for the same reason as v0.3.
SPEACE_CELL_V0_4 = replace(
    SPEACE_CELL_V0_3,
    profile_id="speace-cell-v0.4",
    catalogs=SPEACE_CELL_V0_3.catalogs + ("cat-fintraffic-weather",),
)
