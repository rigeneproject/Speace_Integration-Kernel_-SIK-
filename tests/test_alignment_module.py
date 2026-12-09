import unittest

from sik.alignment import (
    AlignmentDomain,
    AlignmentMode,
    AlignmentRequest,
    AlignmentStatus,
    ChangeClass,
    assess_alignment,
)
from sik.types import Function, Provenance


def catalogue_request(**overrides):
    values = {
        "process_id": "public-catalogue-observation",
        "domains": (AlignmentDomain.IOT, AlignmentDomain.SMART_CITY),
        "jurisdictions": ("EU",),
        "mode": AlignmentMode.OBSERVE,
        "change_class": ChangeClass.OBSERVATION,
        "requested_function": Function.AFFERENT,
        "requested_depth": 0,
        "provenance": Provenance.P1,
        "operator_declared_open": True,
        "source_snapshot_recorded": True,
        "applicability_reviewed": True,
        "terms_snapshot_recorded": True,
    }
    values.update(overrides)
    return AlignmentRequest(**values)


class AlignmentModuleTests(unittest.TestCase):
    def test_declared_open_catalogue_can_be_aligned_for_proposal_only(self):
        result = assess_alignment(catalogue_request())
        self.assertEqual(result.status, AlignmentStatus.ALIGNED_FOR_PROPOSAL)
        self.assertEqual(result.route, "proposal-only")
        self.assertEqual(result.risk_band, "B1")
        self.assertFalse(result.authorises_execution)

    def test_scan_probe_and_credentials_are_blocked(self):
        result = assess_alignment(catalogue_request(scan_or_probe=True, credentials_required=True))
        self.assertEqual(result.status, AlignmentStatus.BLOCKED)
        self.assertTrue(any("SIK-I0" in blocker for blocker in result.blockers))

    def test_missing_terms_snapshot_is_conditional(self):
        result = assess_alignment(catalogue_request(terms_snapshot_recorded=False))
        self.assertEqual(result.status, AlignmentStatus.CONDITIONAL)
        self.assertTrue(any("licence/terms" in item for item in result.required_evidence))

    def test_personal_data_cannot_pass_depth_zero_without_basis(self):
        result = assess_alignment(
            catalogue_request(
                requested_depth=1,
                personal_data=True,
                gdpr_basis_recorded=False,
                assessment_recorded=True,
            )
        )
        self.assertEqual(result.status, AlignmentStatus.BLOCKED)
        self.assertEqual(result.risk_band, "B2")

    def test_dlt_proposal_needs_founder_decision_but_execution_is_blocked(self):
        proposal = assess_alignment(
            catalogue_request(
                domains=(AlignmentDomain.BLOCKCHAIN_DLT,),
                mode=AlignmentMode.PROPOSE,
                smart_contract_or_dlt=True,
            )
        )
        execution = assess_alignment(
            catalogue_request(
                domains=(AlignmentDomain.BLOCKCHAIN_DLT,),
                mode=AlignmentMode.EXECUTE,
                smart_contract_or_dlt=True,
            )
        )
        self.assertEqual(proposal.status, AlignmentStatus.FOUNDER_DECISION)
        self.assertEqual(execution.status, AlignmentStatus.BLOCKED)
        self.assertFalse(execution.authorises_execution)

    def test_actuation_is_b3_and_blocked_by_v04_efferent_cap(self):
        result = assess_alignment(
            catalogue_request(
                domains=(AlignmentDomain.ROBOTICS,),
                mode=AlignmentMode.EXECUTE,
                change_class=ChangeClass.NODE,
                requested_function=Function.EFFERENT,
                requested_depth=1,
                provenance=Provenance.P3,
                founder_owned=True,
                operator_declared_open=False,
                physical_actuation=True,
                safety_relevant=True,
            )
        )
        self.assertEqual(result.status, AlignmentStatus.BLOCKED)
        self.assertEqual(result.risk_band, "B3")
        self.assertEqual(result.route, "X-E")

    def test_model_change_uses_x_f_and_founder_decision(self):
        result = assess_alignment(
            catalogue_request(
                domains=(AlignmentDomain.AGENTIC_AI,),
                change_class=ChangeClass.MODEL_OR_PROVIDER,
                requested_function=Function.ASSOCIATIVE,
                requested_depth=2,
                provenance=Provenance.P3,
            )
        )
        self.assertEqual(result.route, "X-F")
        self.assertEqual(result.status, AlignmentStatus.FOUNDER_DECISION)

    def test_unresolved_conflict_fails_closed_to_founder_review(self):
        result = assess_alignment(catalogue_request(unresolved_conflict=True))
        self.assertEqual(result.status, AlignmentStatus.FOUNDER_DECISION)
        self.assertTrue(any("conflicting" in item for item in result.required_evidence))


if __name__ == "__main__":
    unittest.main()
