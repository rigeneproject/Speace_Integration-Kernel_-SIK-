"""Probes for the documentary agent registry (docs/agents/REGISTRATION.md)."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_agent_registry as registry  # noqa: E402


class AgentRegistryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.records, cls.errors = registry.load_records()

    def test_records_valid_and_index_current(self):
        self.assertEqual(self.errors, [])
        self.assertTrue(self.records)
        self.assertEqual(
            registry.INDEX.read_text(encoding="utf-8"),
            registry.render_index(self.records),
        )

    def test_not_admitted_cannot_claim_depth_or_capabilities(self):
        record = copy.deepcopy(self.records[0])
        record["authority"]["depth_granted"] = 1
        self.assertTrue(registry.validate(record, record["node_id"] + ".json"))
        record = copy.deepcopy(self.records[0])
        record["authority"]["capabilities_granted"] = ["propose"]
        self.assertTrue(registry.validate(record, record["node_id"] + ".json"))

    def test_secret_material_rejected(self):
        record = copy.deepcopy(self.records[0])
        record["environment"] = "token: abcdefgh12345678"
        self.assertTrue(registry.validate(record, record["node_id"] + ".json"))

    def test_registered_record_needs_pr_and_merge_commit(self):
        registered = next(r for r in self.records
                          if r["status"]["documentary"] != "proposed")
        record = copy.deepcopy(registered)
        record["record"]["merge_commit"] = None
        self.assertTrue(registry.validate(record, record["node_id"] + ".json"))


if __name__ == "__main__":
    unittest.main()
