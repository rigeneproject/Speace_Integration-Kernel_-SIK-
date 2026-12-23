"""SIK-ACHAN F3-A: durable ledger (fsync, verified load, truncated tail).

Local test instance only: temporary files, no real node, key or data.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from sik.ledger import (
    Ledger,
    LedgerCorruptError,
    LedgerEmptyError,
    LedgerNotFoundError,
)

POLICY = "p" * 64


class DurableLedgerF3ATest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "ledger.jsonl"

    def tearDown(self):
        self._tmp.cleanup()

    def _write_entries(self, n=3):
        ledger = Ledger(self.path)
        for i in range(n):
            ledger.append("note", {"i": i}, now=100 + i, policy_hash=POLICY)
        return ledger

    def test_append_fsyncs_before_memory(self):
        ledger = Ledger(self.path)
        seen = {}

        def fake_fsync(fd):
            seen["len_during_fsync"] = len(ledger)

        with mock.patch("sik.ledger.os.fsync", side_effect=fake_fsync):
            ledger.append("genesis", {}, now=1, policy_hash=POLICY)
        self.assertEqual(seen["len_during_fsync"], 0)
        self.assertEqual(len(ledger), 1)

        with mock.patch("sik.ledger.os.fsync", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                ledger.append("note", {}, now=2, policy_hash=POLICY)
        # seq not consumed, entry not in memory
        self.assertEqual(len(ledger), 1)

    def test_load_roundtrip(self):
        original = self._write_entries(3)
        loaded, report = Ledger.load(self.path)
        self.assertEqual(loaded.entries(), original.entries())
        self.assertTrue(loaded.verify_chain())
        self.assertEqual(report.entries_loaded, 3)
        self.assertEqual(report.head_seq, 2)
        self.assertFalse(report.truncated_tail)
        entry = loaded.append("note", {"i": 3}, now=103, policy_hash=POLICY)
        self.assertEqual(entry["seq"], 3)
        reloaded, _ = Ledger.load(self.path)
        self.assertEqual(len(reloaded), 4)
        self.assertTrue(reloaded.verify_chain())

    def test_load_truncated_tail_discarded_and_reported(self):
        self._write_entries(3)
        with open(self.path, "ab") as f:
            f.write(b'{"seq": 3, "kind": "no')
        loaded, report = Ledger.load(self.path)
        self.assertEqual(len(loaded), 3)
        self.assertTrue(report.truncated_tail)
        self.assertGreater(report.discarded_bytes, 0)
        # next append truncates the partial line and stays coherent
        loaded.append("note", {"i": 3}, now=103, policy_hash=POLICY)
        reloaded, report2 = Ledger.load(self.path)
        self.assertEqual(len(reloaded), 4)
        self.assertFalse(report2.truncated_tail)
        self.assertTrue(reloaded.verify_chain())

    def test_load_rejects_altered_entry(self):
        self._write_entries(3)
        lines = self.path.read_text(encoding="utf-8").splitlines()
        entry = json.loads(lines[1])
        entry["payload"]["i"] = 999
        lines[1] = json.dumps(entry, sort_keys=True)
        self.path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        with self.assertRaises(LedgerCorruptError) as ctx:
            Ledger.load(self.path)
        self.assertEqual(ctx.exception.seq, 1)

    def test_load_rejects_seq_gap_and_bad_prev_hash(self):
        self._write_entries(3)
        lines = self.path.read_text(encoding="utf-8").splitlines()
        self.path.write_text("\n".join([lines[0], lines[2]]) + "\n", encoding="utf-8")
        with self.assertRaises(LedgerCorruptError):
            Ledger.load(self.path)

        other = Path(self._tmp.name) / "other.jsonl"
        ledger = Ledger(other)
        ledger.append("genesis", {}, now=1, policy_hash=POLICY)
        lines = other.read_text(encoding="utf-8").splitlines()
        entry = json.loads(lines[0])
        entry["prev_hash"] = "f" * 64
        other.write_text(json.dumps(entry, sort_keys=True) + "\n", encoding="utf-8")
        with self.assertRaises(LedgerCorruptError) as ctx:
            Ledger.load(other)
        self.assertEqual(ctx.exception.seq, 0)

    def test_load_rejects_complete_line_with_bad_hash(self):
        self._write_entries(2)
        bad = {"seq": 2, "ts": 102, "prev_hash": "0" * 64, "kind": "note",
               "policy_hash": POLICY, "payload": {}, "entry_hash": "a" * 64}
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(bad, sort_keys=True))  # complete JSON, no newline
        with self.assertRaises(LedgerCorruptError):
            Ledger.load(self.path)

    def test_load_missing_or_empty_file(self):
        with self.assertRaises(LedgerNotFoundError):
            Ledger.load(self.path)
        self.path.write_text("", encoding="utf-8")
        with self.assertRaises(LedgerEmptyError):
            Ledger.load(self.path)

    def test_in_memory_ledger_unchanged(self):
        ledger = Ledger()
        entry = ledger.append("genesis", {"x": 1}, now=1, policy_hash=POLICY)
        self.assertEqual(entry["seq"], 0)
        self.assertEqual(entry["prev_hash"], "0" * 64)
        self.assertTrue(ledger.verify_chain())
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()


# --------------------------------------------------------------------- F3-B
import os as _os
import stat as _stat

from sik import Function, Kernel, Node, Provenance, SelfRecord, TrustPolicy
from sik.canonical import sha256_canonical
from sik.crypto import HAVE_ED25519, ed25519_keypair
from sik.persistence import PermissionError_, SnapshotError, read_snapshot, write_snapshot


@unittest.skipUnless(HAVE_ED25519, "snapshot signature needs optional cryptography")
class SnapshotF3BTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.home.mkdir(mode=0o700)
        _os.chmod(self.home, 0o700)
        self.priv, self.pub = ed25519_keypair()
        policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        self.kernel = Kernel(
            SelfRecord("q_speace", 1, schema, policy.policy_hash()),
            b"founder-root-key-for-tests-only", policy,
            kernel_secret=b"k" * 32, instance_nonce="nonce-f3b-test")
        node = Node("synthetic-1", "tls://synthetic-1.local", Provenance.P4,
                    Function.AFFERENT, attested=True)
        self.kernel.register(node, now=10)
        self.kernel.admit("synthetic-1", Function.AFFERENT, 0, now=11)

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, seq=None, **over):
        entries = self.kernel.ledger.entries()
        kw = dict(
            system_id="q_speace", profile_sha256="a" * 64,
            policy_hash=self.kernel.policy.policy_hash(),
            instance_nonce="nonce-f3b-test",
            ledger_seq=len(entries) - 1 if seq is None else seq,
            ledger_head=entries[-1]["entry_hash"],
            created_at=20, state=self.kernel.state_dict(), signing_key=self.priv)
        kw.update(over)
        return write_snapshot(self.home, **kw)

    def _read(self, **over):
        kw = dict(expected_system_id="q_speace", expected_profile_sha256="a" * 64,
                  expected_instance_nonce="nonce-f3b-test", public_key=self.pub)
        kw.update(over)
        return read_snapshot(self.home, **kw)

    def test_snapshot_roundtrip_state_hash(self):
        info = self._write()
        header, state = self._read()
        self.assertEqual(state, self.kernel.state_dict())
        self.assertEqual(header["state_sha256"], sha256_canonical(state))
        entries = self.kernel.ledger.entries()
        self.assertEqual(header["ledger_seq"], len(entries) - 1)
        self.assertEqual(header["ledger_head"], entries[-1]["entry_hash"])
        self.assertEqual(info.state_sha256, header["state_sha256"])

    def test_snapshot_signature_required(self):
        info = self._write()
        sig = info.path.with_name(info.path.name + ".sig")
        sig.write_text("00" * 64 + "\n", encoding="ascii")
        with self.assertRaises(SnapshotError):
            self._read()
        _, other_pub = ed25519_keypair()
        self._write()
        with self.assertRaises(SnapshotError):
            self._read(public_key=other_pub)
        sig.unlink()
        with self.assertRaises(SnapshotError):
            self._read()

    def test_snapshot_tampered_state_rejected(self):
        info = self._write()
        body = json.loads(info.path.read_text(encoding="utf-8"))
        body["state"]["halted"] = True
        info.path.write_text(json.dumps(body, sort_keys=True), encoding="utf-8")
        _os.chmod(info.path, 0o600)
        with self.assertRaises(SnapshotError):
            self._read()

    def test_snapshot_wrong_instance_rejected(self):
        self._write()
        for over in ({"expected_instance_nonce": "other"},
                     {"expected_system_id": "other"},
                     {"expected_profile_sha256": "b" * 64}):
            with self.assertRaises(SnapshotError):
                self._read(**over)

    def test_snapshot_two_generations_kept(self):
        for seq in (1, 2, 3):
            self._write(seq=seq)
        names = sorted(p.name for p in self.home.iterdir())
        self.assertEqual(names, ["snapshot-2.json", "snapshot-2.json.sig",
                                 "snapshot-3.json", "snapshot-3.json.sig"])

    def test_snapshot_corrupt_latest_no_silent_fallback(self):
        self._write(seq=1)
        info = self._write(seq=2)
        info.path.write_text("{corrupt", encoding="utf-8")
        _os.chmod(info.path, 0o600)
        with self.assertRaises(SnapshotError):
            self._read()

    def test_snapshot_permissions_enforced(self):
        info = self._write()
        _os.chmod(info.path, 0o644)
        with self.assertRaises(PermissionError_):
            self._read()
        _os.chmod(info.path, 0o600)
        _os.chmod(self.home, 0o755)
        with self.assertRaises(PermissionError_):
            self._read()

    def test_snapshot_contains_no_secrets(self):
        info = self._write()
        raw = info.path.read_bytes()
        self.assertNotIn(b"k" * 32, raw)
        self.assertNotIn(b"signature", raw)
        state = json.loads(raw)["state"]
        self.assertTrue(state["capabilities"])
        for cap in state["capabilities"]:
            self.assertNotIn("signature", cap)

    def test_snapshot_atomic_temp_ignored(self):
        self._write()
        (self.home / "snapshot-99.json.tmp").write_text("{partial", encoding="utf-8")
        header, _ = self._read()
        self.assertNotEqual(header["ledger_seq"], 99)


# --------------------------------------------------------------------- F3-C
import shutil as _shutil

from sik.ledger import Ledger as _Ledger
from sik.persistence import (
    RestoreError, close_instance, create_instance, maybe_snapshot, open_instance,
    snapshot_kernel,
)


@unittest.skipUnless(HAVE_ED25519, "restore needs optional cryptography")
class RestoreF3CTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.priv, self.pub = ed25519_keypair()
        self.policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        self.self_record = SelfRecord("q_speace", 1, schema, self.policy.policy_hash())
        self.kernel = create_instance(
            self.home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            instance_nonce="nonce-f3c-test", now=100, signing_key=self.priv)

    def tearDown(self):
        self._tmp.cleanup()

    def _open(self, home=None, now=200):
        close_instance(self.kernel)  # F3-D lock: one live kernel per home
        return open_instance(
            home or self.home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.pub, now=now)

    def _snap(self, now=150):
        return snapshot_kernel(self.home, self.kernel, profile_sha256="a" * 64,
                               created_at=now, signing_key=self.priv)

    def _register_admit(self, node_id="synthetic-1", now=110):
        node = Node(node_id, f"tls://{node_id}.local", Provenance.P4,
                    Function.AFFERENT, attested=True)
        self.kernel.register(node, now=now)
        return self.kernel.admit(node_id, Function.AFFERENT, 0, now=now + 1)

    def test_restore_roundtrip_identical_state(self):
        self._register_admit()
        self._snap()
        before_state = self.kernel.state_dict()
        before_len = len(self.kernel.ledger)
        restored, report = self._open()
        self.assertEqual(restored.state_dict(), before_state)
        self.assertEqual(len(restored.ledger), before_len)  # no new genesis
        self.assertEqual(report.entries_replayed, 0)
        self.assertFalse(report.truncated_tail)

    def test_restore_replays_entries_after_snapshot(self):
        self._register_admit()
        self._snap()
        self._register_admit("synthetic-2", now=120)
        restored, report = self._open()
        self.assertEqual(report.entries_replayed, 2)
        self.assertEqual(restored.state_dict(), self.kernel.state_dict())

    def test_restore_divergent_head_halts(self):
        self._register_admit()
        info = self._snap()
        body = json.loads(info.path.read_text(encoding="utf-8"))
        body["header"]["ledger_head"] = "f" * 64
        # re-sign so only the head divergence can fail
        from sik.crypto import ed25519_sign, envelope
        env = envelope("kernel_snapshot", "q_speace",
                       f"snapshot-{body['header']['ledger_seq']}", body["header"])
        info.path.write_text(json.dumps(body, sort_keys=True), encoding="utf-8")
        _os.chmod(info.path, 0o600)
        sig = info.path.with_name(info.path.name + ".sig")
        sig.write_text(ed25519_sign(self.priv, env) + "\n", encoding="ascii")
        _os.chmod(sig, 0o600)
        with self.assertRaises(RestoreError):
            self._open()

    def test_restore_replay_incoherent_entry_halts(self):
        self._snap()
        ledger, _ = _Ledger.load(self.home / "ledger.jsonl")
        ledger.append("admit", {"node_id": "ghost", "function": "afferent",
                                "depth": 0, "trust": 0.9, "theta": 0.5,
                                "capabilities": []},
                      now=160, policy_hash=self.policy.policy_hash())
        with self.assertRaises(RestoreError):
            self._open()

    def test_restore_clock_rollback_halts(self):
        self._register_admit(now=1000)
        self._snap(now=1010)
        with self.assertRaises(RestoreError):
            self._open(now=800)  # >120s before last ts 1001
        restored, _ = self._open(now=950)  # within tolerance
        self.assertIsNotNone(restored)

    def test_restore_expired_caps_not_renewed(self):
        caps = self._register_admit()
        self._snap()
        restored, report = self._open(now=10 ** 9)
        self.assertGreater(report.expired_capabilities, 0)
        self.assertEqual(restored._caps[caps[0].cap_id].expires, caps[0].expires)

    def test_restore_halted_stays_halted(self):
        self._register_admit()
        self.kernel.halted = True
        self._snap()
        restored, report = self._open()
        self.assertTrue(report.halted)
        self.assertTrue(restored.halted)

    def test_restore_from_isolated_copy(self):
        self._register_admit()
        self._snap()
        copy_home = Path(self._tmp.name) / "copy"
        _shutil.copytree(self.home, copy_home)
        _os.chmod(copy_home, 0o700)
        restored, report = self._open(home=copy_home)
        self.assertEqual(restored.state_dict(), self.kernel.state_dict())
        self.assertEqual(report.ledger_head,
                         self.kernel.ledger.entries()[-1]["entry_hash"])

    def test_create_home_second_genesis_refused(self):
        with self.assertRaises(RestoreError):
            create_instance(
                self.home, self_record=self.self_record,
                root_key=b"founder-root-key-for-tests-only", policy=self.policy,
                kernel_secret=b"k" * 32, profile_sha256="a" * 64,
                instance_nonce="other", now=100, signing_key=self.priv)
        with self.assertRaises(RestoreError):
            self._open(home=Path(self._tmp.name) / "nope")

    def test_snapshot_cadence_trigger(self):
        self.assertIsNone(maybe_snapshot(
            self.home, self.kernel, profile_sha256="a" * 64,
            created_at=150, signing_key=self.priv))
        for i in range(100):
            self.kernel.note("agent_probe", {"i": i}, now=110 + i)
        info = maybe_snapshot(self.home, self.kernel, profile_sha256="a" * 64,
                              created_at=300, signing_key=self.priv)
        self.assertIsNotNone(info)
        self.assertIsNone(maybe_snapshot(
            self.home, self.kernel, profile_sha256="a" * 64,
            created_at=301, signing_key=self.priv))
        self.assertIsNotNone(maybe_snapshot(
            self.home, self.kernel, profile_sha256="a" * 64,
            created_at=302, signing_key=self.priv, shutdown=True))


# --------------------------------------------------------------------- F3-D
import subprocess as _subprocess
import sys as _sys

from sik.persistence import IdempotencyStore, LockError, execute_once


@unittest.skipUnless(HAVE_ED25519, "instance lifecycle needs optional cryptography")
class LockIdempotencyF3DTest(unittest.TestCase):
    # Reuse the F3-C fixture without re-running its tests.
    setUp = RestoreF3CTest.setUp
    tearDown = RestoreF3CTest.tearDown
    _open = RestoreF3CTest._open
    _snap = RestoreF3CTest._snap
    _register_admit = RestoreF3CTest._register_admit

    def test_second_open_refused_by_lock(self):
        with self.assertRaises(LockError):
            open_instance(
                self.home, self_record=self.self_record,
                root_key=b"founder-root-key-for-tests-only", policy=self.policy,
                kernel_secret=b"k" * 32, profile_sha256="a" * 64,
                public_key=self.pub, now=200)
        close_instance(self.kernel)
        restored, _ = self._open()
        close_instance(restored)

    def test_lock_released_by_process_exit(self):
        close_instance(self.kernel)
        code = (
            "import sys; sys.path.insert(0, '.');"
            "from pathlib import Path;"
            "from sik.persistence import InstanceLock;"
            f"InstanceLock.acquire(Path({str(self.home)!r}))"
        )
        _subprocess.run([_sys.executable, "-c", code], check=True,
                        cwd=str(Path(__file__).resolve().parent.parent))
        restored, _ = self._open()  # lock free after child exit
        close_instance(restored)

    def test_fencing_token_monotonic(self):
        close_instance(self.kernel)
        _, r1 = self._open()
        restored2_home = self.home
        close_instance(_)
        _, r2 = open_instance(
            restored2_home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.pub, now=201)
        self.assertGreater(r2.fencing_token, r1.fencing_token)

    def test_wrong_kernel_secret_halts(self):
        close_instance(self.kernel)
        with self.assertRaises(RestoreError):
            open_instance(
                self.home, self_record=self.self_record,
                root_key=b"founder-root-key-for-tests-only", policy=self.policy,
                kernel_secret=b"x" * 32, profile_sha256="a" * 64,
                public_key=self.pub, now=200)
        restored, _ = self._open()
        close_instance(restored)

    def test_idempotent_retry_same_receipt(self):
        calls = []

        def fn():
            calls.append(1)
            self.kernel.note("agent_probe", {"n": len(calls)}, now=120)
            return "noted"

        r1 = execute_once(self.home, self.kernel, node_id="synthetic-1",
                          request_id="req-1", now=120, fn=fn)
        r2 = execute_once(self.home, self.kernel, node_id="synthetic-1",
                          request_id="req-1", now=121, fn=fn)
        self.assertEqual(r1, r2)
        self.assertEqual(len(calls), 1)

    def test_idempotency_survives_restore(self):
        r1 = execute_once(
            self.home, self.kernel, node_id="synthetic-1", request_id="req-9",
            now=120, fn=lambda: (self.kernel.note("agent_probe", {}, now=120), "ok")[1])
        self._snap()
        restored, _ = self._open()
        calls = []
        r2 = execute_once(self.home, restored, node_id="synthetic-1",
                          request_id="req-9", now=130,
                          fn=lambda: calls.append(1) or "dup")
        self.assertEqual(r1, r2)
        self.assertEqual(calls, [])
        close_instance(restored)

    def test_idempotency_key_scoped_by_node(self):
        for node in ("a", "b"):
            execute_once(self.home, self.kernel, node_id=node, request_id="req-1",
                         now=120,
                         fn=lambda: (self.kernel.note("agent_probe", {}, now=120), "ok")[1])
        store = IdempotencyStore(self.home)
        self.assertIsNotNone(store.get("a", "req-1"))
        self.assertIsNotNone(store.get("b", "req-1"))

    def test_idempotency_store_truncated_tail(self):
        execute_once(self.home, self.kernel, node_id="a", request_id="req-1",
                     now=120,
                     fn=lambda: (self.kernel.note("agent_probe", {}, now=120), "ok")[1])
        with open(self.home / "idempotency.jsonl", "ab") as f:
            f.write(b'{"node_id": "a", "requ')
        store = IdempotencyStore(self.home)
        self.assertTrue(store.truncated_tail)
        self.assertIsNotNone(store.get("a", "req-1"))
        # duplicate key in file -> halt
        rec = store.get("a", "req-1")
        with open(self.home / "idempotency.jsonl", "a", encoding="utf-8") as f:
            f.write("\n" + json.dumps(rec, sort_keys=True) + "\n")
        with self.assertRaises(RestoreError):
            IdempotencyStore(self.home)


# --------------------------------------------------------------------- F3-E
import signal as _signal
import time as _time


@unittest.skipUnless(HAVE_ED25519, "crash tests need optional cryptography")
class CrashF3ETest(unittest.TestCase):
    setUp = RestoreF3CTest.setUp
    tearDown = RestoreF3CTest.tearDown
    _open = RestoreF3CTest._open
    _snap = RestoreF3CTest._snap
    _register_admit = RestoreF3CTest._register_admit

    def test_crash_before_ledger_fsync(self):
        self._register_admit()
        self._snap()
        with mock.patch("sik.ledger.os.fsync", side_effect=OSError("crash")):
            with self.assertRaises(Exception):
                self.kernel.note("agent_probe", {"x": 1}, now=130)
        self.assertTrue(self.kernel.halted)  # fail-closed
        restored, report = self._open()
        # The complete line reached the file: act is in ledger, replay coherent.
        self.assertTrue(restored.ledger.verify_chain())
        close_instance(restored)
        # Truncated tail variant: partial line discarded and declared.
        with open(self.home / "ledger.jsonl", "ab") as f:
            f.write(b'{"seq": 99, "kind": "agent_')
        restored, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.pub, now=200)
        self.assertTrue(report.truncated_tail)
        close_instance(restored)

    def test_crash_after_fsync_before_effect(self):
        node = Node("synthetic-1", "tls://synthetic-1.local", Provenance.P4,
                    Function.AFFERENT, attested=True)
        self.kernel.register(node, now=110)
        self._snap()
        # Durable admit entry whose in-memory effect never happened.
        ledger, _ = _Ledger.load(self.home / "ledger.jsonl")
        cap_body = {"cap_id": "cap-000001", "holder": "synthetic-1",
                    "action": "perceive", "resource": "map", "depth": 0,
                    "expires": 10 ** 6}
        ledger.append("admit", {"node_id": "synthetic-1", "function": "afferent",
                                "depth": 0, "trust": 0.9, "theta": 0.5,
                                "capabilities": [cap_body]},
                      now=120, policy_hash=self.policy.policy_hash())
        restored, report = self._open()
        self.assertEqual(report.entries_replayed, 1)
        self.assertIn("cap-000001", restored._caps)
        self.assertTrue(restored.audit(now=200)["ok"])
        close_instance(restored)

    def test_crash_after_effect_before_response_idempotent(self):
        def fn():
            self.kernel.note("agent_probe", {}, now=120)
            return "ok"
        r1 = execute_once(self.home, self.kernel, node_id="a",
                          request_id="req-1", now=120, fn=fn)
        # Response lost; client retries after restore.
        self._snap()
        restored, _ = self._open()
        r2 = execute_once(self.home, restored, node_id="a", request_id="req-1",
                          now=130, fn=lambda: "dup")
        self.assertEqual(r1, r2)
        notes = [e for e in restored.ledger.entries() if e["kind"] == "agent_probe"]
        self.assertEqual(len(notes), 1)
        close_instance(restored)

    def test_crash_idempotency_window_measured(self):
        # Known limit, pinned: crash between effect and record duplicates.
        def fn():
            self.kernel.note("agent_probe", {}, now=120)
            return "ok"
        with mock.patch.object(IdempotencyStore, "record",
                               side_effect=OSError("crash")):
            with self.assertRaises(OSError):
                execute_once(self.home, self.kernel, node_id="a",
                             request_id="req-1", now=120, fn=fn)
        execute_once(self.home, self.kernel, node_id="a", request_id="req-1",
                     now=121, fn=fn)
        notes = [e for e in self.kernel.ledger.entries()
                 if e["kind"] == "agent_probe"]
        self.assertEqual(len(notes), 2)  # measured duplication window

    def test_crash_during_snapshot_write(self):
        self._register_admit()
        self._snap()
        self.kernel.note("agent_probe", {}, now=130)
        with mock.patch("sik.persistence.os.rename", side_effect=OSError("crash")):
            with self.assertRaises(OSError):
                self._snap(now=140)
        restored, report = self._open()
        self.assertEqual(report.entries_replayed, 1)  # previous generation + replay
        close_instance(restored)

    def test_crash_after_snapshot_rename(self):
        self._register_admit()
        real_fsync_dir = __import__("sik.persistence", fromlist=["x"])._fsync_dir
        calls = {"n": 0}

        def flaky(path):
            calls["n"] += 1
            if calls["n"] == 2:  # after .sig rename
                raise OSError("crash")
            return real_fsync_dir(path)

        with mock.patch("sik.persistence._fsync_dir", side_effect=flaky):
            with self.assertRaises(OSError):
                self._snap()
        restored, report = self._open()
        self.assertEqual(report.entries_replayed, 0)  # new generation verified
        close_instance(restored)

    def _child(self, mode):
        code = (
            "import sys, time; sys.path.insert(0, '.');"
            "from pathlib import Path;"
            "from sik import Function, SelfRecord, TrustPolicy;"
            "from sik.persistence import open_instance;"
            "policy = TrustPolicy();"
            "schema = {f.value: {'max_depth': 3, 'max_nodes': 10} for f in Function};"
            "sr = SelfRecord('q_speace', 1, schema, policy.policy_hash());"
            f"home = Path({str(self.home)!r});"
            "k, r = open_instance(home, self_record=sr,"
            " root_key=b'founder-root-key-for-tests-only', policy=policy,"
            " kernel_secret=b'k' * 32, profile_sha256='a' * 64,"
            f" public_key=bytes.fromhex({self.pub.hex()!r}), now=200);"
            "(home / 'ready').write_text('1');"
            + ("[k.note('agent_probe', {'i': i}, now=210 + i) or time.sleep(0.01)"
               " for i in range(10000)]" if mode == "sequence"
               else "time.sleep(60)")
        )
        return _subprocess.Popen(
            [_sys.executable, "-c", code],
            cwd=str(Path(__file__).resolve().parent.parent),
            stdout=_subprocess.DEVNULL, stderr=_subprocess.DEVNULL)

    def _wait_ready(self, proc):
        deadline = _time.time() + 20
        while _time.time() < deadline:
            if (self.home / "ready").exists():
                return
            if proc.poll() is not None:
                self.fail("child exited before ready")
            _time.sleep(0.02)
        self.fail("child not ready in time")

    def test_kill9_at_rest_restore(self):
        self._register_admit()
        self._snap()
        before = self.kernel.state_dict()
        close_instance(self.kernel)
        proc = self._child("rest")
        try:
            self._wait_ready(proc)
            proc.send_signal(_signal.SIGKILL)
            proc.wait(timeout=10)
        finally:
            if proc.poll() is None:
                proc.kill()
        restored, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.pub, now=300)
        self.assertEqual(restored.state_dict(), before)
        self.assertGreaterEqual(report.fencing_token, 2)
        close_instance(restored)

    def test_kill9_mid_sequence_no_partial_effect(self):
        self._register_admit()
        self._snap()
        close_instance(self.kernel)
        proc = self._child("sequence")
        try:
            self._wait_ready(proc)
            deadline = _time.time() + 20
            while _time.time() < deadline:
                lines = (self.home / "ledger.jsonl").read_bytes().count(b"\n")
                if lines >= 8:
                    break
                _time.sleep(0.02)
            proc.send_signal(_signal.SIGKILL)
            proc.wait(timeout=10)
        finally:
            if proc.poll() is None:
                proc.kill()
        restored, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=b"founder-root-key-for-tests-only", policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.pub, now=100000)
        self.assertTrue(restored.ledger.verify_chain())
        self.assertTrue(restored.audit(now=100000)["ok"])
        seqs = [e["seq"] for e in restored.ledger.entries()]
        self.assertEqual(seqs, list(range(len(seqs))))  # no gaps, no partials
        close_instance(restored)
