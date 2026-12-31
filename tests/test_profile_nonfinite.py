"""PROFILE-NONFINITE-01/02/03 regression tests.

Normative counterpart of the 2026-12-30 characterization fixture: non-finite
values (NaN, +/-Infinity) must be refused at profile construction (01), must
not be hashable/signable (02), and must never pass a gate by making a
comparison False (03, negated-form guards). Finite behaviour is unchanged.
"""
import dataclasses
import json
import re
import unittest

from sik import (SPEACE_CELL_V0_1, SPEACE_CELL_V0_2, SPEACE_CELL_V0_3, SPEACE_CELL_V0_4,
                 Function, Kernel, KernelProfile, Node, Provenance, SelfRecord, TrustPolicy)
from sik.canonical import sha256_canonical
from sik.crypto import sign
from sik.policy import Cell
from sik.profile import ProfileError
from sik.types import Capability

ROOT_KEY = b"founder-root-key-for-tests-only"
NAN = float("nan")
INF = float("inf")


def kernel(policy=None):
    policy = policy or TrustPolicy()
    schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
    return Kernel(SelfRecord("q_speace", 1, schema, policy.policy_hash()),
                  ROOT_KEY, policy, kernel_secret=b"k" * 32)


def owned(node_id):
    return Node(node_id, f"tls://{node_id}.local", Provenance.P4, Function.AFFERENT, attested=True)


class TestIngress(unittest.TestCase):
    def test_json_nan_constant_rejected_at_parse(self):
        text = SPEACE_CELL_V0_1.to_json()
        bad = re.sub(r'"capability_ttl": [0-9]+', '"capability_ttl": NaN', text, count=1)
        self.assertNotEqual(bad, text)
        with self.assertRaises(ProfileError):
            KernelProfile.from_json(bad)

    def test_json_infinity_constant_rejected_at_parse(self):
        text = SPEACE_CELL_V0_1.to_json()
        bad = re.sub(r'"unattested_factor": [0-9.]+', '"unattested_factor": Infinity', text, count=1)
        self.assertNotEqual(bad, text)
        with self.assertRaises(ProfileError):
            KernelProfile.from_json(bad)

    def test_programmatic_nonfinite_policy_rejected(self):
        for field in ("unattested_factor", "anomaly_decay"):
            for value in (NAN, INF, -INF):
                with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                    dataclasses.replace(SPEACE_CELL_V0_1.policy, **{field: value})

    def test_programmatic_nonfinite_theta_rejected(self):
        with self.assertRaises(ValueError):
            Cell(NAN, Provenance.P1, ())

    def test_int_fields_reject_float_bool_and_infinity(self):
        with self.assertRaises(ValueError):
            TrustPolicy(capability_ttl=INF)
        with self.assertRaises(ValueError):
            TrustPolicy(dwell={1: 1.5})
        with self.assertRaises(ValueError):
            TrustPolicy(unattested_factor=True)
        with self.assertRaises(ValueError):
            TrustPolicy(anomaly_window=NAN)

    def test_rehashed_nan_profile_no_longer_loads(self):
        # Characterization C1-C4: a profile whose hash was recomputed over NaN
        # content used to load. Construction now refuses it before hashing.
        with self.assertRaises(ValueError):
            dataclasses.replace(SPEACE_CELL_V0_1,
                                policy=dataclasses.replace(SPEACE_CELL_V0_1.policy, anomaly_decay=NAN))


class TestCanonical(unittest.TestCase):
    def test_sha256_canonical_rejects_nonfinite(self):
        for value in (NAN, INF, -INF):
            with self.subTest(value=value), self.assertRaises(ValueError):
                sha256_canonical({"x": value})

    def test_released_profiles_hashes_unchanged(self):
        for prof in (SPEACE_CELL_V0_1, SPEACE_CELL_V0_2, SPEACE_CELL_V0_3, SPEACE_CELL_V0_4):
            with self.subTest(profile=prof.profile_id):
                loaded = KernelProfile.from_json(prof.to_json())
                self.assertEqual(loaded.sha256(), prof.sha256())


class TestGateDefense(unittest.TestCase):
    def test_refusal_with_nan_trust(self):
        k = kernel()
        n = owned("n1")
        k.register(n, 0)
        n.observed_function = Function.AFFERENT
        k.admit("n1", Function.AFFERENT, 0, 0)
        refusal = k._refusal(n, Function.AFFERENT, 1, NAN, 10 + k.policy.dwell.get(1, 0))
        self.assertIsNotNone(refusal)

    def test_record_anomaly_fails_closed_when_decay_mutated_to_nan(self):
        # Defense in depth: even a policy mutated after construction must not
        # leave the reactive quarantine silently inert (characterization C12).
        # The mutated policy can no longer be hashed (NF-02), so the anomaly
        # write halts the kernel fail-closed instead of passing silently.
        from sik.kernel import SIKError
        k = kernel()
        n = owned("n2")
        k.register(n, 0)
        n.observed_function = Function.AFFERENT
        k.admit("n2", Function.AFFERENT, 0, 0)
        k.admit("n2", Function.AFFERENT, 1, 10 + k.policy.dwell.get(1, 0))
        k.policy.anomaly_decay = NAN
        with self.assertRaises(SIKError):
            k.record_anomaly("n2", "probe", 20 + k.policy.dwell.get(1, 0))
        self.assertTrue(k.halted)

    def test_authorize_rejects_nan_expiry(self):
        k = kernel()
        n = owned("n3")
        k.register(n, 0)
        n.observed_function = Function.AFFERENT
        caps = k.admit("n3", Function.AFFERENT, 0, 0)
        cap = caps[0]
        forged = dataclasses.replace(cap, expires=NAN)
        forged = Capability(**forged.body(), signature=sign(k._secret, forged.body()))
        k._caps[forged.cap_id] = forged
        self.assertFalse(k.authorize(forged, forged.action, forged.resource, 10))

    def test_finite_flow_unchanged(self):
        k = kernel()
        n = owned("n4")
        k.register(n, 0)
        n.observed_function = Function.AFFERENT
        caps = k.admit("n4", Function.AFFERENT, 0, 0)
        self.assertTrue(k.authorize(caps[0], caps[0].action, caps[0].resource, 10))
        self.assertFalse(k.authorize(caps[0], caps[0].action, caps[0].resource, 10 ** 12))


if __name__ == "__main__":
    unittest.main()
