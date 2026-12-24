"""SIK-ACHAN F4-C: founder-signed instance key certificate.

Local test instance only: ephemeral keys, no production custody.
"""
import tempfile
import unittest
from pathlib import Path

from sik import Function, SelfRecord, TrustPolicy
from sik.crypto import HAVE_ED25519, Ed25519Root, ed25519_keypair, ed25519_sign, envelope
from sik.persistence import (
    RestoreError, close_instance, create_instance, make_instance_cert,
    open_instance, snapshot_kernel,
)
from transport.admin_channel import AdminChannel, AdminError, sign_command

NONCE = "nonce-f4c-test"
PROFILE = "a" * 64


@unittest.skipUnless(HAVE_ED25519, "certificates need optional cryptography")
class InstanceCertF4CTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.inst_priv, self.inst_pub = ed25519_keypair()
        self.founder_priv, self.founder_pub = ed25519_keypair()
        self.op_priv, self.op_pub = ed25519_keypair()
        self.policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        self.self_record = SelfRecord("q_speace", 1, schema,
                                      self.policy.policy_hash())
        self.kernel = None
        self._seq = 0

    def tearDown(self):
        if self.kernel is not None:
            close_instance(self.kernel)
        self._tmp.cleanup()

    def _cert(self, priv=None, pub=None, epoch=0, valid_from=0,
              valid_until=90 * 86400, nonce=NONCE, profile=PROFILE,
              signer=None):
        return make_instance_cert(
            signer or self.founder_priv, instance_nonce=nonce,
            public_key=pub or self.inst_pub, profile_sha256=profile,
            key_epoch=epoch, valid_from=valid_from, valid_until=valid_until)

    def _create(self, cert="default", now=100):
        self.kernel = create_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.founder_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256=PROFILE,
            instance_nonce=NONCE, now=now, signing_key=self.inst_priv,
            instance_cert=self._cert() if cert == "default" else cert,
            founder_public_key=self.founder_pub)
        return self.kernel

    def _open(self, now=200, pub=None):
        if self.kernel is not None:
            close_instance(self.kernel)
            self.kernel = None
        self.kernel, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.founder_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256=PROFILE,
            public_key=pub or self.inst_pub, now=now,
            founder_public_key=self.founder_pub)
        return self.kernel, report

    def _admin(self):
        admin = AdminChannel(self.home, self.kernel,
                             operator_public_key=self.op_pub,
                             instance_nonce=NONCE)
        admin.founder_public_key = self.founder_pub
        admin.profile_sha256 = PROFILE
        return admin

    def _cmd(self, admin, command, params, now=120):
        self._seq += 1
        body = {"format": "sik-admin-command/1", "command": command,
                "params": params, "actor": "founder", "reason": "test",
                "issued_at": now, "expires_at": now + 300,
                "command_id": f"cmd-{self._seq}", "instance_nonce": NONCE}
        return admin.execute(sign_command(self.op_priv, body), now=now)

    def test_certified_genesis_and_snapshot(self):
        self._create()
        self.assertTrue((self.home / "instance-cert-0.json").exists())
        snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                        created_at=150, signing_key=self.inst_priv,
                        founder_public_key=self.founder_pub)
        restored, _ = self._open()
        self.assertEqual(restored.instance_nonce, NONCE)

    def test_cert_wrong_founder_signature_refused(self):
        other_priv, _ = ed25519_keypair()
        with self.assertRaises(RestoreError):
            self._create(cert=self._cert(signer=other_priv))

    def test_cert_wrong_nonce_or_profile_refused(self):
        with self.assertRaises(RestoreError):
            self._create(cert=self._cert(nonce="other"))
        with self.assertRaises(RestoreError):
            self._create(cert=self._cert(profile="b" * 64))

    def test_cert_expired_snapshot_and_restore_halt(self):
        self._create(cert=self._cert(valid_from=0, valid_until=1000))
        with self.assertRaises(RestoreError):
            snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                            created_at=2000, signing_key=self.inst_priv,
                            founder_public_key=self.founder_pub)
        with self.assertRaises(RestoreError):
            self._open(now=2000)

    def test_snapshot_with_uncertified_key_refused(self):
        self._create()
        other_priv, _ = ed25519_keypair()
        with self.assertRaises(RestoreError):
            snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                            created_at=150, signing_key=other_priv,
                            founder_public_key=self.founder_pub)

    def _rotate(self, sign_with=None):
        new_priv, new_pub = ed25519_keypair()
        new_cert = self._cert(pub=new_pub, epoch=1)
        signed = envelope("instance_key_rotation", NONCE, "1",
                          {"new_public_key": new_pub.hex(), "key_epoch": 1})
        admin = self._admin()
        self._cmd(admin, "rotate_instance_key", {
            "new_cert": new_cert,
            "old_signature": ed25519_sign(sign_with or self.inst_priv, signed)})
        return new_priv, new_pub

    def test_rotate_instance_key_epoch_and_history(self):
        self._create()
        snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                        created_at=110, signing_key=self.inst_priv,
                        founder_public_key=self.founder_pub)
        new_priv, new_pub = self._rotate()
        # historical snapshot (epoch 0 key) still restores
        restored, _ = self._open(now=200, pub=new_pub)
        snapshot_kernel(self.home, restored, profile_sha256=PROFILE,
                        created_at=210, signing_key=new_priv,
                        founder_public_key=self.founder_pub)
        restored2, _ = self._open(now=220, pub=new_pub)
        self.assertEqual(restored2.instance_nonce, NONCE)

    def test_rotate_without_old_key_signature_refused(self):
        self._create()
        other_priv, _ = ed25519_keypair()
        with self.assertRaises(AdminError) as ctx:
            self._rotate(sign_with=other_priv)
        self.assertEqual(ctx.exception.code, "bad_old_signature")
        self.assertFalse((self.home / "instance-cert-1.json").exists())

    def test_revoke_instance_cert_halts_restore(self):
        self._create()
        admin = self._admin()
        self._cmd(admin, "revoke_instance_cert", {"key_epoch": 0})
        with self.assertRaises(RestoreError):
            snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                            created_at=150, signing_key=self.inst_priv,
                            founder_public_key=self.founder_pub)
        with self.assertRaises(RestoreError):
            self._open(now=200)

    def test_legacy_uncertified_instance_unchanged(self):
        self._create(cert=None)
        self.assertFalse(list(self.home.glob("instance-cert-*.json")))
        snapshot_kernel(self.home, self.kernel, profile_sha256=PROFILE,
                        created_at=150, signing_key=self.inst_priv)
        restored, _ = self._open()
        self.assertEqual(restored.instance_nonce, NONCE)
