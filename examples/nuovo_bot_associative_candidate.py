"""Offline candidate registration for the associative node proposal `nuovo-bot-exp-01`.

    python examples/nuovo_bot_associative_candidate.py

Shows, on a throwaway kernel with an ephemeral root key:

1. derive `test-cell-v0.1` from `speace-cell-v0.4` (tighten only);
2. refuse a loosening (`SIK-I10`);
3. register a candidate `associative` node with the *proposed* class `P4`;
4. issue an `AgentHandle` and exercise the proposal-only surface;
5. record `request_promotion` as a ledger note without changing the registry.

This script does not admit, promote or revoke. It is not a live SIK registration and
it does not carry a founder signature. `P4` here is the class named in the documentary
proposal; charter §3.1 still requires the founder to control keys and configuration
before that class can be granted on a real instance.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sik import (  # noqa: E402
    SPEACE_CELL_V0_4,
    AgentHandle,
    Function,
    Node,
    ProfileError,
    Provenance,
)

NODE_ID = "nuovo-bot-exp-01"


def main() -> None:
    body = {name: dict(cell) for name, cell in SPEACE_CELL_V0_4.body_schema.items()}
    body["associative"] = {
        **body["associative"],
        "max_nodes": min(body["associative"]["max_nodes"], 2),
    }
    derived = SPEACE_CELL_V0_4.derive(
        "test-cell-v0.1",
        "test-cell",
        body_schema=body,
        catalogs=("cat-opensensemap",),
        max_proposals=5,
        project_rules=(
            "T1 Candidate associative nodes remain proposal-only until founder admission.",
        ),
    )
    print("derived", derived.profile_id, "parent", derived.parent_sha256[:16])

    try:
        SPEACE_CELL_V0_4.derive(
            "bad-loosen",
            "test-cell",
            catalogs=SPEACE_CELL_V0_4.catalogs + ("cat-anything",),
        )
    except ProfileError as exc:
        print("SIK-I10 refused:", exc)
    else:
        raise SystemExit("SIK-I10: loosening was not refused")

    kernel = derived.build_kernel(root_key=os.urandom(32))
    kernel.register(
        Node(NODE_ID, "tls://nuovo-bot.local", Provenance.P4, Function.ASSOCIATIVE, attested=False),
        now=1,
    )
    handle = AgentHandle(kernel, NODE_ID)
    print(handle.guide())
    print("map gaps", handle.view_map()["gaps"])

    refused = handle.suggest_catalog(
        {"endpoint": "http://198.51.100.4:1883", "licence_url": ""},
        now=2,
    )
    print("suggest_catalog refused:", refused)

    before = [node.record() for node in kernel.registry.nodes()]
    handle.request_promotion(NODE_ID, "associative", 0, {"why": "founder review"}, now=3)
    after = [node.record() for node in kernel.registry.nodes()]
    node = kernel.registry.get(NODE_ID)
    notes = kernel.ledger.entries("agent_request_promotion")
    print("registry unchanged:", before == after)
    print("ledger notes:", len(notes), notes[-1]["kind"])
    print("status", node.status.value, "depth", node.depth)
    print("admitted: no; founder signature required before any live registration")


if __name__ == "__main__":
    main()
