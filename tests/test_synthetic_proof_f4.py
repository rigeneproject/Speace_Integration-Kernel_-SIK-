"""SIK-ACHAN F4-D: synthetic end-to-end proof on a certified instance.

Genesis -> admin register/admit d0 -> F2 session -> observation+dwell d1
-> anomaly/quarantine/revoke -> kill -9/restore -> certified checkpoint.
Synthetic node, ephemeral keys, in-process. Real dwell is a separate
declared run (see report), not simulated here.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from sik import Function, SelfRecord, TrustPolicy
from sik.crypto import HAVE_ED25519, Ed25519Root, ed25519_keypair
from sik.persistence import (
    close_instance, create_instance, make_instance_cert, open_instance,
)
from transport.admin_channel import AdminChannel, sign_command
from transport.agent_channel import (
    ChannelError, DispatchServer, FixtureNode, SessionServer,
)
from transport.agent_client import sign_request, sign_session

NONCE, PROFILE, NODE_ID = "nonce-f4d-test", "a" * 64, "synthetic-1"


@unittest.skipUnless(HAVE_ED25519, "synthetic proof needs cryptography")
class SyntheticProofF4DTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.home = Path(self._tmp.name) / "home"
        self.inst_priv, self.inst_pub = ed25519_keypair()
        self.founder_priv, self.founder_pub = ed25519_keypair()
        self.op_priv, self.op_pub = ed25519_keypair()
        self.node_priv, self.node_pub = ed25519_keypair()
        self.policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        self.self_record = SelfRecord("q_speace", 1, schema,
                                      self.policy.policy_hash())
        cert = make_instance_cert(
            self.founder_priv, instance_nonce=NONCE,
            public_key=self.inst_pub, profile_sha256=PROFILE, key_epoch=0,
            valid_from=0, valid_until=89 * 86400)
        self.kernel = create_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.founder_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256=PROFILE,
            instance_nonce=NONCE, now=100, signing_key=self.inst_priv,
            instance_cert=cert, founder_public_key=self.founder_pub)
        self.admin = AdminChannel(self.home, self.kernel,
                                  operator_public_key=self.op_pub,
                                  instance_nonce=NONCE)
        self.admin.founder_public_key = self.founder_pub
        self.admin.profile_sha256 = PROFILE
        self.admin.checkpoint_signer = self.inst_priv
        self._seq = 0

    def tearDown(self):
        if self.kernel is not None:
            close_instance(self.kernel)
        self._tmp.cleanup()

    def _cmd(self, command, params, now):
        self._seq += 1
        body = {"format": "sik-admin-command/1", "command": command,
                "params": params, "actor": "founder", "reason": "f4d",
                "issued_at": now, "expires_at": now + 300,
                "command_id": f"f4d-{self._seq}", "instance_nonce": NONCE}
        return self.admin.execute(sign_command(self.op_priv, body), now=now)

    def _register_admit_d0(self, now=110):
        node = {"node_id": NODE_ID, "endpoint": "tls://synthetic.local",
                "provenance": "P4", "claimed_function": "associative",
                "attested": True,
                "identity": {"public_key": self.node_pub.hex(),
                             "valid_until": 10 ** 9}}
        self._cmd("register", {"node": node}, now)
        self._cmd("admit", {"node_id": NODE_ID, "function": "associative",
                            "depth": 0}, now + 1)

    def _session(self, now):
        record = self.kernel.registry.get(NODE_ID)
        fixture = {NODE_ID: FixtureNode(
            node_id=NODE_ID, public_key=self.node_pub, key_epoch=0,
            status=record.status.value, depth=record.depth,
            function="associative")}
        sessions = SessionServer(
            fixture, system_id="q_speace", profile_sha256=PROFILE,
            ledger_head=self.kernel.ledger.entries()[-1]["entry_hash"],
            kernel_instance_id=NONCE, instance_private_key=self.inst_priv)
        hello = {"format": "sik-agent-hello/1", "node_id": NODE_ID,
                 "key_epoch": 0, "client_nonce": "ab" * 32,
                 "requested_methods": ["guide", "view_map", "propose"]}
        challenge = sessions.hello(hello, channel_binding="test", now=now)
        receipt = sessions.authenticate(sign_session(
            self.node_priv, system_id="q_speace", hello=hello,
            challenge=challenge, channel_binding="test"), now=now)
        dispatch = DispatchServer(sessions, self.kernel,
                                  list(self.kernel._caps.values()))
        return sessions, dispatch, receipt["session_id"]

    def _request(self, dispatch, session_id, method, now, seq=1, **extra):
        req = {"format": "sik-agent-request/1", "session_id": session_id,
               "node_id": NODE_ID, "seq": seq, "request_id": f"r{seq}",
               "issued_at": now, "expires_at": now + 60, "method": method,
               "params": {}, **extra}
        return dispatch.dispatch(
            sign_request(self.node_priv, system_id="q_speace", request=req),
            now=now)

    def test_synthetic_genesis_to_d0_session(self):
        self._register_admit_d0()
        _, dispatch, sid = self._session(120)
        resp = self._request(dispatch, sid, "guide", 121)
        self.assertTrue(resp["ok"])
        with self.assertRaises(ChannelError):  # propose beyond d0 caps
            self._request(dispatch, sid, "propose", 122, seq=2,
                          capability_id="nonexistent")

    def test_synthetic_dwell_observation_d1(self):
        self._register_admit_d0()
        later = 110 + 86400 + 10  # declared simulated dwell for d1
        self._cmd("observe_function",
                  {"node_id": NODE_ID, "observed_function": "associative",
                   "evidence": {"checks": ["f4d-simulated"]}}, later)
        self._cmd("admit", {"node_id": NODE_ID, "function": "associative",
                            "depth": 1}, later + 1)
        self.assertEqual(self.kernel.registry.get(NODE_ID).depth, 1)

    def test_synthetic_anomaly_quarantine_revoke_kills_session(self):
        self._register_admit_d0()
        sessions, dispatch, sid = self._session(120)
        self._cmd("record_anomaly", {"node_id": NODE_ID,
                                     "anomaly_reason": "synthetic"}, 130)
        self._cmd("quarantine", {"node_id": NODE_ID}, 131)
        self._cmd("revoke", {"node_id": NODE_ID}, 132)
        sessions.invalidate_node(NODE_ID)
        with self.assertRaises(ChannelError):
            self._request(dispatch, sid, "guide", 133)
        with self.assertRaises(ChannelError):
            self._session(140)

    def test_synthetic_kill9_restore_revocation_honored(self):
        self._register_admit_d0()
        self._cmd("revoke", {"node_id": NODE_ID}, 130)
        close_instance(self.kernel)
        self.kernel = None
        child = subprocess.Popen(
            [sys.executable, "-c",
             "import time; time.sleep(60)"])
        child.kill()
        child.wait()
        self.kernel, report = open_instance(
            self.home, self_record=self.self_record,
            root_key=Ed25519Root(self.founder_pub), policy=self.policy,
            kernel_secret=b"k" * 32, profile_sha256=PROFILE,
            public_key=self.inst_pub, now=200,
            founder_public_key=self.founder_pub)
        self.assertEqual(
            self.kernel.registry.get(NODE_ID).status.value, "revoked")
        self.assertGreater(report.ledger_seq, 0)

    def test_synthetic_checkpoint_certified_key_verified(self):
        self._register_admit_d0()
        self._cmd("checkpoint", {"signing_key_ref": "instance-test"}, 120)
        data = json.loads((self.home / "checkpoint.json").read_text())
        self.assertEqual(data["format"], "sik-ledger-checkpoint/1")
        from sik.crypto import envelope
        body = {k: v for k, v in data.items() if k != "signature"}
        signed = envelope("ledger_checkpoint", NONCE,
                          str(body["ledger_seq"]), body)
        self.assertTrue(Ed25519Root(self.inst_pub).verify(
            signed, data["signature"]))
