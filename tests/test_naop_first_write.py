"""Regression tests for the first NAOP ledger write on Windows, using synthetic data."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sik.ledger import Ledger
from sik_naop.engine import RUN_DIR
from sik_naop.simulator import Sandbox, T0


class FirstWrite(unittest.TestCase):
    def test_start_reopen_stop(self):
        with tempfile.TemporaryDirectory() as folder:
            box = Sandbox(Path(__file__).resolve().parents[1], Path(folder))
            box.enable(["wake-muse"])
            run = box.engine().start("wake-muse", "synthetic", T0)
            state = box.root / RUN_DIR
            self.assertTrue((state / "checkpoint.json").is_file())
            self.assertFalse((state / "checkpoint.intent.json").exists())
            self.assertTrue(box.engine().runs[run]["open"])
            self.assertEqual(box.engine().stop("synthetic", T0 + 1, plan="wake-muse")["closed_runs"], [run])
            self.assertFalse(box.engine().runs[run]["open"])
            self.assertFalse(box.engine().tasks)

    @unittest.skipUnless(os.name == "nt", "Windows write-through publication")
    def test_failed_publication_leaves_no_first_entry(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.jsonl"
            ledger = Ledger(path)
            with patch("sik.ledger.windows_publish", side_effect=PermissionError("blocked")):
                with self.assertRaises(PermissionError):
                    ledger.append("note", {}, T0, "a" * 64)
            self.assertEqual(len(ledger), 0)
            self.assertEqual(list(path.parent.iterdir()), [])
