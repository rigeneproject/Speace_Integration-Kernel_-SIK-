"""Probes for the documentary device registry (docs/devices/REGISTRATION.md)."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_device_registry as registry  # noqa: E402


class DeviceRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.errors = registry.load_records()

    def test_records_valid_and_index_current(self):
        self.assertEqual(self.errors, [])
        self.assertEqual(len(self.records), 5)
        self.assertEqual(
            registry.INDEX.read_text(encoding="utf-8"),
            registry.render_index(self.records),
        )

    def test_no_device_operating_for_sik(self):
        self.assertFalse(any(r["status"]["operating_for_sik"] for r in self.records))
        self.assertTrue(
            all(r["status"]["technical_admission"] == "not_admitted" for r in self.records)
        )

    def test_aggregate_cannot_be_admitted_or_operating(self):
        record = copy.deepcopy(
            next(r for r in self.records if r["record_kind"] == "catalogue_source_aggregate")
        )
        record["status"]["technical_admission"] = "admitted"
        record["status"]["operating_for_sik"] = True
        self.assertTrue(registry.validate(record, record["record_id"] + ".json"))

    def test_not_admitted_cannot_claim_depth_or_capabilities(self):
        record = copy.deepcopy(self.records[0])
        record["status"]["depth_granted"] = 1
        self.assertTrue(registry.validate(record, record["record_id"] + ".json"))
        record = copy.deepcopy(self.records[0])
        record["status"]["capabilities_granted"] = ["report_telemetry"]
        self.assertTrue(registry.validate(record, record["record_id"] + ".json"))

    def test_public_privacy_keys_rejected(self):
        for key in ("candidate_id", "latitude", "longitude", "endpoint"):
            record = copy.deepcopy(self.records[0])
            record[key] = "must-not-be-public"
            self.assertTrue(registry.validate(record, record["record_id"] + ".json"))

    def test_secret_material_rejected(self):
        record = copy.deepcopy(self.records[0])
        record["description"] = "token: abcdefgh12345678"
        self.assertTrue(registry.validate(record, record["record_id"] + ".json"))

    def test_registered_record_needs_pr_and_merge_commit(self):
        record = copy.deepcopy(self.records[0])
        record["status"]["documentary"] = "documentary_registered"
        self.assertTrue(registry.validate(record, record["record_id"] + ".json"))


if __name__ == "__main__":
    unittest.main()
