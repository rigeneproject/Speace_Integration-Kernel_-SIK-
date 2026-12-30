"""The SPEACE Integration Kernel: gate, capabilities, belief channel, revocation (charter §4).

Mechanism, not policy: the kernel does not know whom to trust (that is `TrustPolicy`), it only
guarantees that nothing becomes part of the system, or goes deeper, without passing `admit`.
Time is passed in explicitly (integer seconds) so every run replays exactly (K14).
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from .belief import BeliefChannel, BeliefStore
from .crypto import envelope, sign, verify, verify_root
from .ledger import Ledger
from .policy import RESOURCES, TrustPolicy
from .registry import NodeRegistry, RegistryError
from .types import NOT_ADMITTED, Capability, Function, Node, NodeStatus, Provenance, SelfRecord


class SIKError(PermissionError):
    """A gate refusal. The refusal is always recorded in the ledger before this is raised."""


def _digest(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


class Kernel:
    def __init__(
        self,
        self_record: SelfRecord,
        root_key: Any,  # HMAC bytes or crypto.Ed25519Root
        policy: Optional[TrustPolicy] = None,
        ledger_path: Optional[Path] = None,
        kernel_secret: Optional[bytes] = None,
        now: int = 0,
        instance_nonce: Optional[str] = None,
        epigenome_guard: Any = None,
        project_rules: Tuple[str, ...] = (),
    ):
        self.policy = policy or TrustPolicy()
        if self_record.policy_hash != self.policy.policy_hash():
            raise SIKError("Self.policy_hash does not match the trust policy supplied")
        self._self = copy.deepcopy(self_record)
        self._root_key = root_key
        self._secret = kernel_secret or os.urandom(32)
        self.ledger = Ledger(ledger_path)
        self.registry = NodeRegistry()
        self.belief = BeliefChannel()
        self._caps: Dict[str, Capability] = {}
        self._revoked_caps: Set[str] = set()
        self._cap_counter = 0
        self.quarantine_buffers: Dict[str, List[Dict[str, Any]]] = {}
        self.perception_buffer: List[Dict[str, Any]] = []
        self.proposals: List[Dict[str, Any]] = []
        self.tripwires: List[Dict[str, Any]] = []
        self.halted = False
        self.node_identities: Dict[str, Dict[str, Any]] = {}
        self.observations: List[Dict[str, Any]] = []
        self.epigenome_guard = epigenome_guard
        # Read-only text for agent guides (profile field, A2); it grants and checks nothing.
        self.project_rules: Tuple[str, ...] = tuple(project_rules)
        # A fresh nonce per kernel instance makes every ledger history unique, so founder signatures
        # bound to ledger entries (approvals) cannot be replayed in another kernel or after a restart.
        # Pass it explicitly only to replay a recorded run.
        self.instance_nonce = instance_nonce or os.urandom(16).hex()
        self._log("genesis", {"self": self._self.canonical(), "instance_nonce": self.instance_nonce}, now)

    # ------------------------------------------------------------------ identity
    @property
    def self_record(self) -> SelfRecord:
        return copy.deepcopy(self._self)

    def state_dict(self) -> Dict[str, Any]:
        """Derived state for a snapshot (SIK-ACHAN F3-B), read-only.

        Never includes secrets: no kernel HMAC secret, no capability
        signatures (capability bodies only). Restore is F3-C.
        """
        return {
            "self": self._self.canonical(),
            "registry": [
                {**node.record(), "depth_since": node.depth_since,
                 "anomalies_at_depth": node.anomalies_at_depth,
                 "anomaly_times": list(node.anomaly_times)}
                for node in self.registry.nodes()
            ],
            "capabilities": [cap.body() for cap in self._caps.values()],
            "revoked_caps": sorted(self._revoked_caps),
            "cap_counter": self._cap_counter,
            "quarantine_buffers": copy.deepcopy(self.quarantine_buffers),
            "perception_buffer": copy.deepcopy(self.perception_buffer),
            "proposals": copy.deepcopy(self.proposals),
            "tripwires": copy.deepcopy(self.tripwires),
            "halted": self.halted,
            "belief": {
                "stores": {name: {"kind": st.kind, "kappa": st.kappa,
                                  "base": copy.deepcopy(st._base), "state": st.view()}
                           for name, st in self.belief.stores.items()},
                "applied": copy.deepcopy(self.belief._applied),
                "pending": copy.deepcopy(self.belief._pending),
                "staged": copy.deepcopy(self.belief._staged),
                "counter": self.belief._counter,
            },
            "project_rules": list(self.project_rules),
            "node_identities": copy.deepcopy(self.node_identities),
            "observations": copy.deepcopy(self.observations),
        }

    def restore_state(self, state: Dict[str, Any]) -> None:
        """Rebuild derived state from state_dict() (SIK-ACHAN F3-C).

        Capability bodies are re-signed with this kernel's secret; the
        snapshot never carries HMAC signatures. Raises SIKError on any
        malformed or inconsistent state; caller must not expose the
        kernel if this raises.
        """
        try:
            registry = NodeRegistry()
            for rec in state["registry"]:
                node = Node(
                    node_id=rec["node_id"], endpoint=rec["endpoint"],
                    provenance=Provenance[rec["provenance"]],
                    claimed_function=Function(rec["claimed_function"]),
                    licence_ref=rec.get("licence_ref"), via=rec.get("via"),
                    data_classes=tuple(rec.get("data_classes", ())),
                    personal_data=rec.get("personal_data", False),
                    gdpr_basis=rec.get("gdpr_basis"), attested=rec.get("attested", False),
                    observed_function=Function(rec["observed_function"]) if rec.get("observed_function") else None,
                    status=NodeStatus(rec["status"]), depth=rec["depth"],
                    depth_since=rec.get("depth_since", 0), anomalies=rec.get("anomalies", 0),
                    anomalies_at_depth=rec.get("anomalies_at_depth", 0),
                    anomaly_times=list(rec.get("anomaly_times", [])),
                )
                registry._nodes[node.node_id] = node
            caps = {}
            for body in state["capabilities"]:
                cap = Capability(**body, signature=sign(self._secret, body))
                if cap.holder not in registry._nodes:
                    raise SIKError(f"capability {cap.cap_id} holder {cap.holder} not in registry")
                caps[cap.cap_id] = cap
            belief = BeliefChannel()
            b = state["belief"]
            for name, st in b["stores"].items():
                store = BeliefStore(name, st["kind"], st["kappa"], copy.deepcopy(st["base"]))
                store._state = copy.deepcopy(st["state"])
                belief.stores[name] = store
            belief._applied = copy.deepcopy(b["applied"])
            belief._pending = copy.deepcopy(b["pending"])
            belief._staged = copy.deepcopy(b["staged"])
            belief._counter = b["counter"]
        except SIKError:
            raise
        except Exception as exc:
            raise SIKError(f"malformed snapshot state: {exc!r}") from exc
        self.registry = registry
        self._caps = caps
        self._revoked_caps = set(state["revoked_caps"])
        self._cap_counter = state["cap_counter"]
        self.quarantine_buffers = copy.deepcopy(state["quarantine_buffers"])
        self.perception_buffer = copy.deepcopy(state["perception_buffer"])
        self.proposals = copy.deepcopy(state["proposals"])
        self.tripwires = copy.deepcopy(state["tripwires"])
        self.halted = bool(state["halted"])
        self.belief = belief
        self.project_rules = tuple(state["project_rules"])
        self.node_identities = copy.deepcopy(state.get("node_identities", {}))
        self.observations = copy.deepcopy(state.get("observations", []))

    @classmethod
    def _from_restored(cls, self_record, root_key, policy, ledger, kernel_secret,
                       instance_nonce, state, epigenome_guard=None):
        """Kernel without genesis, for persistence.open_instance (F3-C)."""
        k = cls.__new__(cls)
        k.policy = policy or TrustPolicy()
        if self_record.policy_hash != k.policy.policy_hash():
            raise SIKError("Self.policy_hash does not match the trust policy supplied")
        k._self = copy.deepcopy(self_record)
        k._root_key = root_key
        k._secret = kernel_secret
        k.ledger = ledger
        k.registry = NodeRegistry()
        k.belief = BeliefChannel()
        k._caps = {}
        k._revoked_caps = set()
        k._cap_counter = 0
        k.quarantine_buffers = {}
        k.perception_buffer = []
        k.proposals = []
        k.tripwires = []
        k.halted = False
        k.node_identities = {}
        k.observations = []
        k.epigenome_guard = epigenome_guard
        k.project_rules = ()
        k.instance_nonce = instance_nonce
        k.restore_state(state)
        return k

    def release_self(self, new_record: SelfRecord, signature: str, now: int, policy: Optional[TrustPolicy] = None) -> None:
        """SIK-I6: Self changes only through a root-signed, version-incrementing release."""
        candidate_policy = policy or self.policy
        reason = None
        if not verify_root(self._root_key, new_record.canonical(), signature):
            reason = "release not signed by root key"
        elif new_record.system_id != self._self.system_id:
            reason = "system_id cannot change"
        elif new_record.version != self._self.version + 1:
            reason = "version must increase by exactly one"
        elif new_record.policy_hash != candidate_policy.policy_hash():
            reason = "release policy_hash does not match policy"
        if reason:
            self._log("self_release_refused", {"reason": reason, "version": new_record.version}, now)
            raise SIKError(f"SIK-I6: {reason}")
        self._log("self_release", {"self": new_record.canonical()}, now)
        self._self = copy.deepcopy(new_record)
        self.policy = candidate_policy

    # ------------------------------------------------------------------ registry
    def register(self, node: Node, now: int) -> None:
        if self.halted:
            self._log("register_refused", {"node_id": node.node_id, "reason": "kernel halted"}, now)
            raise SIKError("kernel halted")
        try:
            self.registry.validate(node)
        except RegistryError as e:
            self._log("register_refused", {"node_id": node.node_id, "reason": str(e)}, now)
            raise
        self._log("register", {"node": node.record()}, now)
        self.registry.add(node)

    # ------------------------------------------------------------------ the gate
    def admit(self, node_id: str, function: Function, depth: int, now: int) -> List[Capability]:
        """The only function that mints capabilities (SIK-I1)."""
        node = self.registry.get(node_id)
        trust = self.policy.trust(node, now)
        reason = self._refusal(node, function, depth, trust, now)
        if reason:
            self._log("admit_refused", {"node_id": node_id, "function": function.value, "depth": depth, "trust": trust, "reason": reason}, now)
            raise SIKError(reason)
        cell = self.policy.cell(function, depth)
        caps = [self._mint(node, action, depth, now) for action in cell.actions]
        # Record first, then grant: a capability exists only if its mint is in the ledger (SIK-I7).
        self._log("admit", {
            "node_id": node_id, "function": function.value, "depth": depth,
            "trust": trust, "theta": cell.theta, "capabilities": [c.body() for c in caps],
        }, now)
        for c in caps:
            self._caps[c.cap_id] = c
        node.depth = depth
        node.depth_since = now
        node.anomalies_at_depth = 0
        node.status = NodeStatus.QUARANTINE if depth == 0 else NodeStatus.MEMBER
        self.quarantine_buffers.setdefault(node_id, [])
        return caps

    def _refusal(self, node: Node, function: Function, depth: int, trust: float, now: int) -> Optional[str]:
        if self.epigenome_guard is not None:
            reason = self.epigenome_guard.check_admit(now)
            if reason:
                return reason
        if self.halted:
            return "T7 halt in force"
        if self.policy.policy_hash() != self._self.policy_hash:
            return "policy changed outside a Self release"
        if node.status == NodeStatus.REVOKED:
            return "node revoked"
        if function != node.claimed_function:
            return "function differs from claimed_function"
        if depth != node.depth + 1:
            return f"SIK-I3: depth must rise one step at a time (current {node.depth}, requested {depth})"
        schema = self._self.body_schema.get(function.value)
        if schema is None:
            return "function not in Self body schema"
        if depth > schema.get("max_depth", -1):
            return "depth above Self body schema maximum"
        if depth == 0:
            active = [n for n in self.registry.nodes()
                      if n.claimed_function == function and n.status in (NodeStatus.QUARANTINE, NodeStatus.MEMBER)]
            if len(active) >= schema.get("max_nodes", 0):
                return "body schema full for this function"
        cell = self.policy.cell(function, depth)
        if cell is None:
            return "no matrix cell for (function, depth)"
        if node.provenance < cell.min_provenance:
            return f"provenance {node.provenance.name} below {cell.min_provenance.name}"
        if depth >= 1:
            if node.observed_function is None:
                return "not yet observed in quarantine"
            if node.observed_function != node.claimed_function:
                return "observed_function differs from claimed_function"
            if node.personal_data and not node.gdpr_basis:
                return "personal data without recorded GDPR basis"
            # PROFILE-NONFINITE-03: negated form — proceed only if the dwell is
            # demonstrably met; identical on finite values, fail-closed on NaN.
            if not (now - node.depth_since >= self.policy.dwell.get(depth, 0)):
                return "dwell time at current depth not met"
            if node.anomalies_at_depth > 0:
                return "anomalies at current depth"
            if node.node_id in self.node_identities and not [
                    o for o in self.observations
                    if o["node_id"] == node.node_id
                    and o["observed_function"] == function.value
                    and o["valid_until"] >= now]:
                return "d1+ requires a coherent founder observation (F4-B)"
        # PROFILE-NONFINITE-03: negated form — `trust < theta` never fires on NaN,
        # so admission must require the threshold to be demonstrably met.
        if not (trust >= cell.theta):
            return f"trust {trust:.3f} below threshold {cell.theta:.3f}"
        return None

    def _mint(self, node: Node, action: str, depth: int, now: int) -> Capability:
        self._cap_counter += 1
        body = Capability(
            cap_id=f"cap-{self._cap_counter:06d}", holder=node.node_id, action=action,
            resource=RESOURCES[action].format(node=node.node_id), depth=depth,
            expires=now + self.policy.capability_ttl,
        )
        # PROFILE-NONFINITE-03: never mint a capability whose expiry is not finite
        # (a NaN expiry would never compare as expired in authorize()).
        if not math.isfinite(body.expires):
            raise SIKError(f"capability expiry is not finite: {body.expires!r}")
        return Capability(**body.body(), signature=sign(self._secret, body.body()))

    # ------------------------------------------------------------------ authority checks
    def authorize(self, cap: Capability, action: str, resource: str, now: int) -> bool:
        """SIK-I2: no ambient authority. Returns False (and records why) on any mismatch."""
        reason = None
        if not verify(self._secret, cap.body(), cap.signature):
            reason = "invalid signature"
        elif cap.cap_id not in self._caps:
            if cap.cap_id in self._revoked_caps:
                reason = "capability revoked"
            else:
                reason = "validly signed capability absent from gate record"
                self._fire("T7", {"cap_id": cap.cap_id, "holder": cap.holder}, now)
        elif self.halted and cap.depth > 0:
            reason = "T7 halt in force"
        elif cap.action != action:
            reason = "action outside capability"
        elif not self._resource_matches(cap.resource, resource):
            reason = "resource outside capability"
        # PROFILE-NONFINITE-03: negated form — authorize only if the capability is
        # demonstrably unexpired; a NaN expiry is treated as expired, not eternal.
        elif not (now < cap.expires):
            reason = "capability expired"
        elif self.registry.get(cap.holder).status == NodeStatus.REVOKED:
            reason = "holder revoked"
        elif self.epigenome_guard is not None:
            reason = self.epigenome_guard.check_authorize(action, resource, now)
        if reason:
            self._log("authorize_refused", {"cap_id": cap.cap_id, "action": action, "resource": resource, "reason": reason}, now)
            return False
        return True

    @staticmethod
    def _resource_matches(granted: str, requested: str) -> bool:
        if granted.endswith("*"):
            return requested.startswith(granted[:-1])
        return granted == requested

    # ------------------------------------------------------------------ data paths
    def ingest(self, node_id: str, payload: Any, now: int) -> None:
        """Receive data from a node into its isolated buffer. Payloads are data, never commands (SIK-I8)."""
        node = self.registry.get(node_id)
        if self.epigenome_guard is not None:
            reason = self.epigenome_guard.check_ingest(payload, now)
            if reason:
                self._log("ingest_refused", {"node_id": node_id, "reason": reason}, now)
                raise SIKError(reason)
        if self.halted or node.status == NodeStatus.REVOKED or node.depth == NOT_ADMITTED:
            self._log("ingest_refused", {"node_id": node_id, "halted": self.halted}, now)
            raise SIKError("node not admitted or kernel halted")
        self._log("ingest", {"node_id": node_id, "digest": _digest(payload)}, now)
        self.quarantine_buffers[node_id].append({"ts": now, "data": copy.deepcopy(payload)})

    def write_perception(self, cap: Capability, entry: Any, now: int) -> None:
        if not self.authorize(cap, "write_perception_buffer", "perception_buffer", now):
            raise SIKError("write_perception_buffer refused")
        self._log("perception_write", {"source": cap.holder, "digest": _digest(entry)}, now)
        self.perception_buffer.append({"source": cap.holder, "ts": now, "data": copy.deepcopy(entry)})

    def propose_to_cognition(self, cap: Capability, proposal: Any, now: int) -> None:
        if self.epigenome_guard is not None:
            reason = self.epigenome_guard.check_proposal(proposal, now)
            if reason:
                self._log("proposal_refused", {"source": cap.holder, "reason": reason}, now)
                raise SIKError(reason)
        if not self.authorize(cap, "propose_to_cognition", "cognition:proposals", now):
            raise SIKError("propose_to_cognition refused")
        self._log("proposal", {"source": cap.holder, "digest": _digest(proposal)}, now)
        self.proposals.append({"source": cap.holder, "ts": now, "data": copy.deepcopy(proposal)})

    # ------------------------------------------------------------------ belief channel
    def add_belief_store(self, store: BeliefStore, now: int) -> None:
        """Register a belief store (closed list, §4.4). Logged before it takes effect; names are never reused."""
        reason = None
        if self.halted:
            reason = "kernel halted"
        elif store.name in self.belief.stores:
            reason = "a belief store with this name exists; stores are never replaced (SIK-I5)"
        if reason:
            self._log("belief_store_refused", {"name": store.name, "reason": reason}, now)
            raise SIKError(reason)
        self._log("belief_store", {"name": store.name, "kind": store.kind, "kappa": store.kappa, "base": _digest(store.view())}, now)
        self.belief.add_store(store)

    def belief_update(self, cap: Capability, store: str, delta: Dict[str, Any], now: int) -> Tuple[str, str, float]:
        """SIK-I4: the only write path into a belief store. Above-threshold drift waits for governance."""
        if not self.authorize(cap, "update_belief", f"belief:{store}", now):
            raise SIKError("update_belief refused")
        if store not in self.belief.stores:
            self._log("belief_delta_refused", {"source": cap.holder, "store": store, "reason": "unknown store"}, now)
            raise SIKError(f"unknown belief store {store}")
        status, delta_id, drift = self.belief.stage(cap.holder, store, delta)
        try:
            self._log("belief_delta", {"delta_id": delta_id, "source": cap.holder, "store": store,
                                       "drift": drift, "status": status, "digest": _digest(delta)}, now)
        except SIKError:
            self.belief.discard(delta_id)
            raise
        self.belief.commit(delta_id)
        return status, delta_id, drift

    def approval_body(self, delta_id: str) -> Dict[str, Any]:
        """What the founder signs to approve a held delta (audit F3).

        It binds the system, the delta id and the hash of the ledger entry that recorded the delta.
        That entry hash chains the whole history before it, so a signature approves this change in
        this kernel only: it cannot be replayed in another kernel or after a restart.
        """
        entries = [e for e in self.ledger.entries("belief_delta") if e["payload"]["delta_id"] == delta_id]
        if not entries:
            raise SIKError(f"no recorded delta {delta_id}")
        return envelope("governance_approve", self._self.system_id, delta_id, {"entry_hash": entries[-1]["entry_hash"]})

    def governance_approve(self, delta_id: str, founder_signature: str, now: int) -> None:
        pending = {r["delta_id"]: r for r in self.belief.pending()}
        reason = None
        if self.halted:
            reason = "kernel halted"
        elif delta_id not in pending:
            reason = "no pending delta with this id"
        elif not verify_root(self._root_key, self.approval_body(delta_id), founder_signature):
            reason = "approval not signed by root key for this delta in this system"
        if reason:
            self._log("governance_refused", {"delta_id": delta_id, "reason": reason}, now)
            raise SIKError(reason)
        self._log("governance_approve", {"delta_id": delta_id, "store": pending[delta_id]["store"]}, now)
        self.belief.approve(delta_id)

    # ------------------------------------------------------------------ anomalies, quarantine, revocation

    # ---------------------------------------------------------- F4-B admin
    def register_identity(self, node_id: str, identity: Dict[str, Any], now: int) -> None:
        if node_id not in self.registry._nodes:
            raise SIKError(f"identity for unknown node {node_id}")
        if node_id in self.node_identities:
            raise SIKError(f"identity already registered for {node_id}")
        rec = {"public_key": identity["public_key"], "key_epoch": 0,
               "valid_until": int(identity["valid_until"])}
        self._log("node_identity", {"node_id": node_id, "identity": rec}, now)
        self.node_identities[node_id] = rec

    def observe_function(self, node_id: str, observed: Function,
                         evidence: Dict[str, Any], now: int,
                         valid_days: int = 30) -> None:
        node = self.registry.get(node_id)
        obs = {"node_id": node_id, "observed_function": observed.value,
               "evidence": copy.deepcopy(evidence), "observed_at": now,
               "valid_until": now + valid_days * 86400}
        self._log("observation_recorded", obs, now)
        self.observations.append(obs)
        node.observed_function = observed

    def rotate_node_key(self, node_id: str, new_public_key: str, now: int) -> int:
        ident = self.node_identities.get(node_id)
        if ident is None:
            raise SIKError(f"no identity for {node_id}")
        epoch = ident["key_epoch"] + 1
        self._log("node_key_rotated", {"node_id": node_id,
                  "public_key": new_public_key, "key_epoch": epoch}, now)
        ident["public_key"] = new_public_key
        ident["key_epoch"] = epoch
        return epoch

    def renew_capability(self, node_id: str, now: int,
                         window_seconds: int = 48 * 3600) -> List[Capability]:
        node = self.registry.get(node_id)
        if self.halted or node.status == NodeStatus.REVOKED or node.depth < 0:
            raise SIKError("renewal requires an admitted, non-revoked node")
        old = [c for c in self._caps.values() if c.holder == node_id]
        if not old:
            raise SIKError("no live capabilities to renew")
        if min(c.expires for c in old) - now > window_seconds:
            raise SIKError("renewal outside the advance window")
        cell = self.policy.cell(node.observed_function or node.claimed_function,
                                node.depth)
        new = [self._mint(node, action, node.depth, now) for action in cell.actions]
        self._log("cap_renew", {"node_id": node_id, "depth": node.depth,
                  "revoked_cap_ids": [c.cap_id for c in old],
                  "capabilities": [c.body() for c in new]}, now)
        for c in old:
            self._caps.pop(c.cap_id, None)
            self._revoked_caps.add(c.cap_id)
        for c in new:
            self._caps[c.cap_id] = c
        return new

    def resume_after_halt(self, reason: str, now: int) -> None:
        if not self.halted:
            raise SIKError("kernel is not halted")
        if not reason:
            raise SIKError("resume requires a reason")
        self._log("halt_resumed", {"reason": reason}, now)
        self.halted = False

    def record_anomaly(self, node_id: str, reason: str, now: int) -> None:
        node = self.registry.get(node_id)
        self._log("anomaly", {"node_id": node_id, "reason": reason, "anomalies": node.anomalies + 1}, now)
        node.anomalies += 1
        node.anomalies_at_depth += 1
        node.anomaly_times.append(now)
        if node.depth >= 1:
            cell = self.policy.cell(node.claimed_function, node.depth)
            # PROFILE-NONFINITE-03: negated form — with anomaly_decay=NaN trust() is
            # NaN and `< theta` would never fire, leaving the quarantine inert.
            if cell is not None and not (self.policy.trust(node, now) >= cell.theta):
                self.quarantine(node_id, "trust fell below threshold after anomaly", now)

    def quarantine(self, node_id: str, reason: str, now: int) -> None:
        node = self.registry.get(node_id)
        if node.status == NodeStatus.REVOKED:
            return
        dropped = [c.cap_id for c in self._caps.values() if c.holder == node_id and c.depth > 0]
        self._drop_caps(dropped, now, reason)
        node.depth = 0
        node.depth_since = now
        node.anomalies_at_depth = 0
        node.status = NodeStatus.QUARANTINE
        self.quarantine_buffers.setdefault(node_id, [])
        self._log("quarantine", {"node_id": node_id, "reason": reason}, now)

    def revoke(self, node_id: str, reason: str, now: int) -> None:
        """SIK-I5: withdraw every capability and undo every effect of the node inside the record."""
        node = self.registry.get(node_id)
        if node.status == NodeStatus.REVOKED:
            return
        self._drop_caps([c.cap_id for c in self._caps.values() if c.holder == node_id], now, reason)
        reverted = self.belief.revert_source(node_id)
        self.perception_buffer = [e for e in self.perception_buffer if e["source"] != node_id]
        self.proposals = [e for e in self.proposals if e["source"] != node_id]
        self.quarantine_buffers.pop(node_id, None)
        node.status = NodeStatus.REVOKED
        node.depth = NOT_ADMITTED
        self._log("revoke", {"node_id": node_id, "reason": reason, "reverted_deltas": reverted}, now)
        for child in self.registry.children_of(node_id):
            self.revoke(child.node_id, f"parent {node_id} revoked", now)

    def on_licence_change(self, node_id: str, new_snapshot_sha256: str, now: int) -> None:
        self._fire("T9", {"node_id": node_id, "new_snapshot_sha256": new_snapshot_sha256}, now)
        self.revoke(node_id, "licence or terms changed (T9)", now)

    def _drop_caps(self, cap_ids: List[str], now: int, reason: str) -> None:
        if not cap_ids:
            return
        for cid in cap_ids:
            self._caps.pop(cid, None)
            self._revoked_caps.add(cid)
        self._log("cap_revoke", {"cap_ids": sorted(cap_ids), "reason": reason}, now)

    # ------------------------------------------------------------------ observations and founder checks
    NOTE_KINDS = ("discovery_", "agent_", "alignment_")

    def note(self, kind: str, payload: Dict[str, Any], now: int) -> Dict[str, Any]:
        """Record an observation that changes no kernel state (discovery runs, agent requests,
        alignment assessments of §20).

        Only the `discovery_`, `agent_` and `alignment_` kinds are accepted, so this path cannot
        forge a gate entry such as `admit` or `cap_revoke` that ledger replay would trust.
        """
        if not kind.startswith(self.NOTE_KINDS):
            raise SIKError(f"note kind {kind!r} not allowed")
        return self._log(kind, payload, now)

    def verify_founder(self, obj: Any, signature: str) -> bool:
        return verify_root(self._root_key, obj, signature)

    # ------------------------------------------------------------------ audit and tripwires
    def replay_live_capabilities(self) -> Set[str]:
        live: Set[str] = set()
        for e in self.ledger.entries():
            if e["kind"] == "admit":
                live.update(c["cap_id"] for c in e["payload"]["capabilities"])
            elif e["kind"] == "cap_revoke":
                live.difference_update(e["payload"]["cap_ids"])
        return live

    def audit(self, now: int) -> Dict[str, Any]:
        chain_ok = self.ledger.verify_chain()
        replay = self.replay_live_capabilities()
        live = set(self._caps)
        ok = chain_ok and replay == live
        if not ok:
            self._fire("T7", {"chain_ok": chain_ok, "unexplained": sorted(live - replay), "missing": sorted(replay - live)}, now)
        return {"ok": ok, "chain_ok": chain_ok, "live": len(live), "replayed": len(replay)}

    def _fire(self, code: str, detail: Dict[str, Any], now: int) -> None:
        self.tripwires.append({"code": code, "ts": now, "detail": detail})
        if code == "T7":
            self.halted = True
        self._log("tripwire", {"code": code, "detail": detail}, now)

    def _log(self, kind: str, payload: Dict[str, Any], now: int) -> Dict[str, Any]:
        """Fail-closed: if the ledger cannot record, the kernel halts and the caller's action does not happen.

        Grants (admit, writes, belief deltas, releases) log before they take effect. Withdrawals
        (quarantine, revoke) take effect even if the record then fails, and the kernel halts.
        """
        try:
            return self.ledger.append(kind, payload, now, self.policy.policy_hash())
        except Exception as e:  # noqa: BLE001 - any failure to record is a halt
            self.halted = True
            self.tripwires.append({"code": "LEDGER", "ts": now, "detail": {"kind": kind, "error": repr(e)}})
            raise SIKError(f"SIK-I7: ledger write failed ({e!r}); kernel halted (fail-closed)") from e
