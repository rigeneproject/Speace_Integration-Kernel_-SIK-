"""SIK-ACHAN F4-A: founder admin channel (signed envelopes, fixed surface).

Local test instance only: synthetic node, ephemeral keys, no socket.
"""
import tempfile
import unittest
from pathlib import Path

from sik import Function, SelfRecord, TrustPolicy
from sik.crypto import HAVE_ED25519, ed25519_keypair, ed25519_sign
from sik.persistence import (
    close_instance, create_instance, open_instance, snapshot_kernel,
)
from transport.admin_channel import AdminChannel, AdminError, sign_command

NONCE = "nonce-f4a-test"
NODE = {"node_id": "synthetic-1", "endpoint": "tls://synthetic-1.local",
        "provenance": "P4", "claimed_function": "afferent", "attested": True}


@unittest.skipUnless(HAVE_ED25519, "admin channel needs optional cryptography")
class AdminChannelF4ATest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.inst_priv, self.inst_pub = ed25519_keypair()
        self.op_priv, self.op_pub = ed25519_keypair()
        self.root_priv, self.root_pub = ed25519_keypair()
        from sik.crypto import Ed25519Root
        self.policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        self.self_record = SelfRecord("q_speace", 1, schema,
                                      self.policy.policy_hash())
        self.kernel = create_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.root_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            instance_nonce=NONCE, now=100, signing_key=self.inst_priv)
        self.admin = AdminChannel(self.home, self.kernel,
                                  operator_public_key=self.op_pub,
                                  instance_nonce=NONCE)
        self._seq = 0

    def tearDown(self):
        close_instance(self.kernel)
        self._tmp.cleanup()

    def _cmd(self, command, params, now=110, **over):
        self._seq += 1
        body = {"format": "sik-admin-command/1", "command": command,
                "params": params, "actor": "founder", "reason": "test",
                "issued_at": now, "expires_at": now + 300,
                "command_id": f"cmd-{self._seq}", "instance_nonce": NONCE}
        body.update(over)
        return sign_command(self.op_priv, body)

    def _register_admit(self):
        self.admin.execute(self._cmd("register", {"node": NODE}), now=110)
        return self.admin.execute(
            self._cmd("admit", {"node_id": "synthetic-1",
                                "function": "afferent", "depth": 0}, now=111),
            now=111)

    def test_admin_register_admit_roundtrip(self):
        receipt = self._register_admit()
        node = self.kernel.registry.get("synthetic-1")
        self.assertEqual(node.depth, 0)
        self.assertTrue(self.kernel._caps)
        self.assertEqual(receipt["ledger_seq"],
                         len(self.kernel.ledger) - 1)

    def test_admin_entry_records_actor_reason_hash(self):
        self._register_admit()
        admin = [e for e in self.kernel.ledger.entries()
                 if e["kind"].startswith("admin_")]
        self.assertEqual([e["kind"] for e in admin],
                         ["admin_register", "admin_admit"])
        for e in admin:
            self.assertEqual(e["payload"]["actor"], "founder")
            self.assertEqual(e["payload"]["reason"], "test")
            self.assertEqual(len(e["payload"]["command_sha256"]), 64)

    def test_admin_retry_idempotent(self):
        env = self._cmd("register", {"node": NODE})
        r1 = self.admin.execute(env, now=110)
        before = len(self.kernel.ledger)
        r2 = self.admin.execute(env, now=112)
        self.assertEqual(r1, r2)
        self.assertEqual(len(self.kernel.ledger), before)

    def test_admin_command_id_conflict_refused(self):
        env = self._cmd("register", {"node": NODE})
        self.admin.execute(env, now=110)
        other = self._cmd("revoke", {"node_id": "synthetic-1"},
                          command_id=env["command_id"])
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(other, now=111)
        self.assertEqual(ctx.exception.code, "command_id_conflict")
        self.assertNotEqual(
            self.kernel.registry.get("synthetic-1").status.value, "revoked")

    def test_admin_bad_signature_refused(self):
        env = self._cmd("register", {"node": NODE})
        env = {**env, "reason": "tampered"}
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env, now=110)
        self.assertEqual(ctx.exception.code, "bad_signature")
        self.assertEqual(len(self.kernel.ledger), 1)  # genesis only

    def test_admin_expired_and_wrong_instance_refused(self):
        env = self._cmd("register", {"node": NODE}, now=110)
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env, now=1000)
        self.assertEqual(ctx.exception.code, "expired")
        env2 = self._cmd("register", {"node": NODE},
                         instance_nonce="other-instance")
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env2, now=110)
        self.assertEqual(ctx.exception.code, "wrong_instance")

    def test_admin_unknown_command_and_extra_fields_refused(self):
        env = self._cmd("request_promotion", {"node_id": "x"})
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env, now=110)
        self.assertEqual(ctx.exception.code, "unknown_command")
        env2 = {**self._cmd("register", {"node": NODE}), "extra": 1}
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env2, now=110)
        self.assertEqual(ctx.exception.code, "bad_fields")

    def test_admin_root_signed_commands_need_root_signature(self):
        new_record = {"system_id": "q_speace", "version": 2,
                      "body_schema": self.self_record.body_schema,
                      "policy_hash": self.policy.policy_hash()}
        bad = self._cmd("release_self", {"new_record": new_record,
                                         "root_signature": "00" * 64})
        with self.assertRaises(Exception):
            self.admin.execute(bad, now=110)
        self.assertEqual(self.kernel.self_record.version, 1)
        good = self._cmd("release_self", {
            "new_record": new_record,
            "root_signature": ed25519_sign(self.root_priv, new_record)})
        self.admin.execute(good, now=111)
        self.assertEqual(self.kernel.self_record.version, 2)

    def test_admin_replay_after_restore(self):
        self._register_admit()
        snapshot_kernel(self.home, self.kernel, profile_sha256="a" * 64,
                        created_at=120, signing_key=self.inst_priv)
        self.admin.execute(
            self._cmd("quarantine", {"node_id": "synthetic-1"}, now=130),
            now=130)
        before = self.kernel.state_dict()
        close_instance(self.kernel)
        from sik.crypto import Ed25519Root
        restored, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.root_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.inst_pub, now=200)
        self.kernel = restored
        self.assertEqual(restored.state_dict(), before)
        self.assertGreaterEqual(report.entries_replayed, 2)


@unittest.skipUnless(HAVE_ED25519, "admin channel needs optional cryptography")
class AdminCommandsF4BTest(AdminChannelF4ATest):
    def _register_identity_admit(self):
        self.node_priv, self.node_pub = ed25519_keypair()
        node = {**NODE, "identity": {"public_key": self.node_pub.hex(),
                                     "valid_until": 10 ** 9}}
        self.admin.execute(self._cmd("register", {"node": node}), now=110)
        self.admin.execute(self._cmd(
            "admit", {"node_id": "synthetic-1", "function": "afferent",
                      "depth": 0}, now=111), now=111)

    def test_observe_then_admit_d1(self):
        self._register_identity_admit()
        self.admin.execute(self._cmd("observe_function", {
            "node_id": "synthetic-1", "observed_function": "afferent",
            "evidence": {"checks": ["quarantine-clean"]}}, now=120), now=120)
        later = 111 + 86400 + 10
        self.admin.execute(self._cmd(
            "admit", {"node_id": "synthetic-1", "function": "afferent",
                      "depth": 1}, now=later), now=later)
        self.assertEqual(self.kernel.registry.get("synthetic-1").depth, 1)

    def test_admit_d1_without_observation_refused(self):
        self._register_identity_admit()
        # observed_function set by hand is not a founder observation
        from sik.types import Function as F
        self.kernel.registry.get("synthetic-1").observed_function = F.AFFERENT
        later = 111 + 86400 + 10
        with self.assertRaises(Exception):
            self.admin.execute(self._cmd(
                "admit", {"node_id": "synthetic-1", "function": "afferent",
                          "depth": 1}, now=later), now=later)
        self.assertEqual(self.kernel.registry.get("synthetic-1").depth, 0)

    def _rotation(self, sign_with):
        new_priv, new_pub = ed25519_keypair()
        from sik.crypto import envelope as _env
        signed = _env("node_key_rotation", NONCE, "synthetic-1",
                      {"node_id": "synthetic-1",
                       "new_public_key": new_pub.hex(), "key_epoch": 1})
        return new_pub, self._cmd("rotate_node_key", {
            "node_id": "synthetic-1", "new_public_key": new_pub.hex(),
            "old_signature": ed25519_sign(sign_with, signed)}, now=120)

    def test_rotate_node_key_epoch_and_old_key_dead(self):
        self._register_identity_admit()
        new_pub, env = self._rotation(self.node_priv)
        self.admin.execute(env, now=120)
        ident = self.kernel.node_identities["synthetic-1"]
        self.assertEqual(ident["key_epoch"], 1)
        self.assertEqual(ident["public_key"], new_pub.hex())
        # old key can no longer rotate
        _, env2 = self._rotation(self.node_priv)
        with self.assertRaises(AdminError):
            self.admin.execute(env2, now=121)

    def test_rotate_without_old_signature_refused(self):
        self._register_identity_admit()
        other_priv, _ = ed25519_keypair()
        _, env = self._rotation(other_priv)
        with self.assertRaises(AdminError) as ctx:
            self.admin.execute(env, now=120)
        self.assertEqual(ctx.exception.code, "bad_old_signature")
        self.assertEqual(
            self.kernel.node_identities["synthetic-1"]["key_epoch"], 0)

    def test_renew_capability_same_depth_old_dead(self):
        self._register_identity_admit()
        old_ids = set(self.kernel._caps)
        self.assertTrue(old_ids)
        near_expiry = 111 + 7 * 86400 - 3600
        self.admin.execute(self._cmd(
            "renew_capability", {"node_id": "synthetic-1"},
            now=near_expiry), now=near_expiry)
        self.assertTrue(old_ids <= self.kernel._revoked_caps)
        self.assertFalse(old_ids & set(self.kernel._caps))
        self.assertEqual(self.kernel.registry.get("synthetic-1").depth, 0)
        for cap in self.kernel._caps.values():
            self.assertGreater(cap.expires, near_expiry)

    def test_renew_depth_change_refused(self):
        self._register_identity_admit()
        with self.assertRaises(AdminError):
            self.admin.execute(self._cmd(
                "renew_capability", {"node_id": "synthetic-1", "depth": 1},
                now=120), now=120)
        # outside advance window also refused
        with self.assertRaises(Exception):
            self.admin.execute(self._cmd(
                "renew_capability", {"node_id": "synthetic-1"}, now=120),
                now=120)

    def test_checkpoint_signed_and_verifiable(self):
        self._register_identity_admit()
        self.admin.checkpoint_signer = self.inst_priv
        self.admin.execute(self._cmd(
            "checkpoint", {"signing_key_ref": "instance-test"}, now=120),
            now=120)
        import json as _json
        import stat as _stat
        path = self.home / "checkpoint.json"
        record = _json.loads(path.read_text())
        self.assertEqual(_stat.S_IMODE(path.stat().st_mode), 0o600)
        from sik.crypto import Ed25519Root, envelope as _env
        body = {k: record[k] for k in
                ("format", "instance_nonce", "ledger_seq", "ledger_head", "ts")}
        signed = _env("ledger_checkpoint", NONCE, str(body["ledger_seq"]), body)
        self.assertTrue(Ed25519Root(self.inst_pub).verify(
            signed, record["signature"]))
        entries = self.kernel.ledger.entries()
        # checkpoint head precedes the admin_checkpoint receipt entry
        self.assertEqual(record["ledger_head"],
                         entries[record["ledger_seq"]]["entry_hash"])

    def test_resume_after_halt_founder_only(self):
        self.kernel.halted = True
        snapshot_kernel(self.home, self.kernel, profile_sha256="a" * 64,
                        created_at=120, signing_key=self.inst_priv)
        close_instance(self.kernel)
        from sik.crypto import Ed25519Root
        restored, _ = open_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.root_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.inst_pub, now=200)
        self.kernel = restored
        self.assertTrue(restored.halted)  # halt survives restore
        admin = AdminChannel(self.home, restored,
                             operator_public_key=self.op_pub,
                             instance_nonce=NONCE)
        self.admin = admin
        admin.execute(self._cmd("resume_after_halt", {}, now=210), now=210)
        self.assertFalse(restored.halted)

    def test_resume_without_reason_refused(self):
        self.kernel.halted = True
        env = self._cmd("resume_after_halt", {}, now=120, reason="")
        with self.assertRaises(AdminError):
            self.admin.execute(env, now=120)
        self.assertTrue(self.kernel.halted)

    def test_f4b_replay_after_restore(self):
        self._register_identity_admit()
        snapshot_kernel(self.home, self.kernel, profile_sha256="a" * 64,
                        created_at=115, signing_key=self.inst_priv)
        self.admin.execute(self._cmd("observe_function", {
            "node_id": "synthetic-1", "observed_function": "afferent",
            "evidence": {"checks": []}}, now=120), now=120)
        new_pub, env = self._rotation(self.node_priv)
        self.admin.execute(env, now=121)
        before = self.kernel.state_dict()
        close_instance(self.kernel)
        from sik.crypto import Ed25519Root
        restored, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.root_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256="a" * 64,
            public_key=self.inst_pub, now=200)
        self.kernel = restored
        self.assertEqual(restored.state_dict(), before)
        self.assertEqual(
            restored.node_identities["synthetic-1"]["key_epoch"], 1)
