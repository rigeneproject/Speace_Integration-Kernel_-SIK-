import unittest
from dataclasses import replace

from spece_macro import (
    Epigenome, GenomeManifest, ImpactAssessment, ImpactDirection,
    IntegrationTask, Objective, ReplayGuard, SwarmEnvelope, SwarmMessageKind,
    validate_epigenome, validate_genome_manifest, validate_impact,
    validate_integration_task, validate_objective, validate_swarm_envelope,
)

H = "a" * 64


def manifest():
    return GenomeManifest(
        manifest_id="genome-1", version="0.1.0", charter_sha256=H,
        self_sha256="b" * 64, policy_sha256="c" * 64,
        root_profile="speace-cell-v0.4", regulatory_register_version="2026-12-09",
        objective_library_version="0.1.0", issued_at=100, expires_at=200,
        signer_id="founder", signature_ref="sig:fixture",
    )


class SpeceMacroOfflineTests(unittest.TestCase):
    def test_manifest_valid_but_never_authorises(self):
        result = validate_genome_manifest(manifest(), now=150)
        self.assertTrue(result.ok)
        self.assertFalse(result.authorises_execution)

    def test_manifest_rejects_bad_hash_and_expiry(self):
        bad = replace(manifest(), charter_sha256="nope")
        self.assertFalse(validate_genome_manifest(bad, now=150).ok)
        self.assertFalse(validate_genome_manifest(manifest(), now=200).ok)

    def test_epigenome_binds_manifest_and_only_tightens(self):
        m = manifest()
        epi = Epigenome(
            epigenome_id="epi-it-1", manifest_digest=m.digest(), jurisdiction="IT",
            domain="iot", restrictions=("catalogue_only", "proposal_only"),
            budgets={"max_proposals_per_day": 3}, issued_at=100, expires_at=180,
            approver_id="founder", signature_ref="sig:fixture",
        )
        self.assertTrue(validate_epigenome(epi, m, now=150).ok)
        widening = replace(epi, restrictions=("direct_device_contact",))
        self.assertFalse(validate_epigenome(widening, m, now=150).ok)
        unbound = replace(epi, manifest_digest=H)
        self.assertFalse(validate_epigenome(unbound, m, now=150).ok)
        outliving = replace(epi, expires_at=201)
        self.assertFalse(validate_epigenome(outliving, m, now=150).ok)

    def test_objective_requires_baseline_tradeoffs_and_accountability(self):
        objective = Objective(
            objective_id="obj-sdg11-1", source="Agenda 2030", source_version="2015",
            sdg=11, target="11.6", problem="air quality", affected_parties=("residents",),
            lawful_basis="public catalogue licence", baseline_value=42.0,
            baseline_unit="ug/m3", indicator="PM2.5 annual mean",
            uncertainty="sensor calibration unknown", trade_offs=("coverage bias",),
            accountable_person="founder", review_date="2027-01-01",
            evidence_refs=("catalogue:fixture",),
        )
        self.assertTrue(validate_objective(objective).ok)
        self.assertFalse(validate_objective(replace(objective, sdg=18)).ok)
        self.assertFalse(validate_objective(replace(objective, trade_offs=())).ok)
        self.assertFalse(validate_objective(replace(objective, accountable_person="")).ok)

    def test_impact_is_per_dimension_without_aggregate(self):
        impact = ImpactAssessment(
            objective_id="obj-sdg11-1",
            dimensions={"health": ImpactDirection.UNKNOWN, "cost": ImpactDirection.NEGATIVE},
            evidence_refs=("report:fixture",), uncertainty="no counterfactual yet",
        )
        self.assertTrue(validate_impact(impact).ok)
        self.assertFalse(hasattr(impact, "score"))
        bad = replace(impact, dimensions={"health": 0.7})
        self.assertFalse(validate_impact(bad).ok)

    def test_swarm_envelope_and_replay_guard(self):
        envelope = SwarmEnvelope(
            message_id="msg-1", kind=SwarmMessageKind.ANNOUNCE,
            sender_id="cell-a", recipient_id="cell-b", treaty_id="treaty-1",
            scope=("catalogue:read",), payload_sha256=H, nonce="nonce-1",
            issued_at=100, expires_at=200, signature_ref="sig:fixture",
        )
        self.assertTrue(validate_swarm_envelope(envelope, now=150).ok)
        guard = ReplayGuard()
        self.assertTrue(guard.check_and_record(envelope, now=150).ok)
        self.assertFalse(guard.check_and_record(envelope, now=150).ok)
        self.assertFalse(validate_swarm_envelope(replace(envelope, scope=()), now=150).ok)
        self.assertFalse(validate_swarm_envelope(envelope, now=200).ok)

    def test_integration_task_requires_stop_rule_and_licence(self):
        task = IntegrationTask(
            task_id="task-1", problem="fragmented catalogue",
            affected_parties=("operator", "residents"),
            lawful_basis="operator-declared open catalogue",
            licence_or_consent="CC-BY-4.0 snapshot recorded",
            interface="catalogue API metadata only", baseline="no shared catalogue",
            expected_effect="one auditable proposal", uncertainty="schema drift",
            risks_and_trade_offs=("personal-data flags",),
            accountable_person="founder", stop_rule="stop on licence withdrawal",
            review_date="2027-01-01",
        )
        self.assertTrue(validate_integration_task(task).ok)
        self.assertFalse(validate_integration_task(replace(task, stop_rule="")).ok)
        self.assertFalse(validate_integration_task(replace(task, licence_or_consent="")).ok)


if __name__ == "__main__":
    unittest.main()
