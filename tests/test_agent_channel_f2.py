"""SIK-ACHAN F2-A tests: framing, schemas, typed errors. No socket, no keys."""

import unittest

from transport.agent_channel import (
    MAX_FRAME_BYTES,
    ChannelError,
    FrameDecoder,
    canonical_bytes,
    encode_frame,
    validate_hello,
    validate_request,
)

NONCE = "ab" * 32


def hello(**overrides):
    obj = {
        "format": "sik-agent-hello/1",
        "node_id": "synthetic-agent-01",
        "key_epoch": 0,
        "client_nonce": NONCE,
        "requested_methods": ["guide", "view_map"],
    }
    obj.update(overrides)
    return obj


def request(**overrides):
    obj = {
        "format": "sik-agent-request/1",
        "session_id": "sess-1",
        "node_id": "synthetic-agent-01",
        "seq": 1,
        "request_id": "req-1",
        "issued_at": 1_000,
        "expires_at": 1_060,
        "method": "guide",
        "params": {},
        "signature": "c2ln",
    }
    obj.update(overrides)
    return obj


class TestFraming(unittest.TestCase):
    def test_roundtrip(self):
        frame = encode_frame(hello())
        self.assertEqual(FrameDecoder().feed(frame), [hello()])

    def test_incremental_feed(self):
        frame = encode_frame(request())
        decoder = FrameDecoder()
        self.assertEqual(decoder.feed(frame[:3]), [])
        self.assertEqual(decoder.feed(frame[3:9]), [])
        self.assertEqual(decoder.feed(frame[9:]), [request()])

    def test_two_frames_one_feed(self):
        data = encode_frame(hello()) + encode_frame(request())
        self.assertEqual(FrameDecoder().feed(data), [hello(), request()])

    def test_oversized_encode_refused(self):
        with self.assertRaises(ChannelError) as ctx:
            encode_frame({"blob": "x" * MAX_FRAME_BYTES})
        self.assertEqual(ctx.exception.code, "frame_too_large")

    def test_oversized_header_refused_before_body(self):
        header = (MAX_FRAME_BYTES + 1).to_bytes(4, "big")
        with self.assertRaises(ChannelError) as ctx:
            FrameDecoder().feed(header)
        self.assertEqual(ctx.exception.code, "frame_too_large")

    def test_non_canonical_body_refused(self):
        body = b'{"b": 1, "a": 2}'
        frame = len(body).to_bytes(4, "big") + body
        with self.assertRaises(ChannelError) as ctx:
            FrameDecoder().feed(frame)
        self.assertEqual(ctx.exception.code, "schema")

    def test_non_object_body_refused(self):
        body = canonical_bytes([1, 2])
        frame = len(body).to_bytes(4, "big") + body
        with self.assertRaises(ChannelError):
            FrameDecoder().feed(frame)

    def test_invalid_json_refused(self):
        body = b"not json"
        frame = len(body).to_bytes(4, "big") + body
        with self.assertRaises(ChannelError):
            FrameDecoder().feed(frame)


class TestHelloSchema(unittest.TestCase):
    def test_valid_hello(self):
        self.assertEqual(validate_hello(hello()), hello())

    def test_extra_field_refused(self):
        with self.assertRaises(ChannelError) as ctx:
            validate_hello(hello(admin=True))
        self.assertEqual(ctx.exception.code, "schema")

    def test_missing_field_refused(self):
        obj = hello()
        del obj["key_epoch"]
        with self.assertRaises(ChannelError):
            validate_hello(obj)

    def test_method_outside_surface_refused(self):
        with self.assertRaises(ChannelError) as ctx:
            validate_hello(hello(requested_methods=["guide", "admit"]))
        self.assertEqual(ctx.exception.code, "method_not_allowed")

    def test_duplicate_methods_refused(self):
        with self.assertRaises(ChannelError):
            validate_hello(hello(requested_methods=["guide", "guide"]))

    def test_bad_nonce_refused(self):
        with self.assertRaises(ChannelError):
            validate_hello(hello(client_nonce="xyz"))

    def test_bool_key_epoch_refused(self):
        with self.assertRaises(ChannelError):
            validate_hello(hello(key_epoch=True))


class TestRequestSchema(unittest.TestCase):
    def test_valid_guide(self):
        self.assertEqual(validate_request(request()), request())

    def test_admin_method_refused(self):
        with self.assertRaises(ChannelError) as ctx:
            validate_request(request(method="revoke", params={}))
        self.assertEqual(ctx.exception.code, "method_not_allowed")

    def test_extra_top_field_refused(self):
        with self.assertRaises(ChannelError):
            validate_request(request(urgent=True))

    def test_guide_params_must_be_empty(self):
        with self.assertRaises(ChannelError):
            validate_request(request(params={"scope": "all"}))

    def test_window_too_long_refused(self):
        with self.assertRaises(ChannelError):
            validate_request(request(expires_at=1_000 + 121))

    def test_expired_window_refused(self):
        with self.assertRaises(ChannelError):
            validate_request(request(expires_at=1_000))

    def test_seq_zero_refused(self):
        with self.assertRaises(ChannelError):
            validate_request(request(seq=0))

    def test_propose_requires_capability_id(self):
        with self.assertRaises(ChannelError) as ctx:
            validate_request(request(method="propose", params={"proposal": {"x": 1}}))
        self.assertEqual(ctx.exception.code, "capability_refused")

    def test_propose_with_capability_id_ok(self):
        obj = request(
            method="propose", params={"proposal": {"x": 1}}, capability_id="cap-1"
        )
        self.assertEqual(validate_request(obj), obj)

    def test_capability_id_on_guide_refused(self):
        with self.assertRaises(ChannelError):
            validate_request(request(capability_id="cap-1"))

    def test_oversized_proposal_refused(self):
        obj = request(
            method="propose",
            params={"proposal": "x" * 9_000},
            capability_id="cap-1",
        )
        with self.assertRaises(ChannelError):
            validate_request(obj)

    def test_suggest_catalog_https_ok(self):
        obj = request(
            method="suggest_catalog",
            params={
                "endpoint": "https://example.org/catalog",
                "licence_url": "https://example.org/terms",
            },
        )
        self.assertEqual(validate_request(obj), obj)

    def test_suggest_catalog_http_refused(self):
        obj = request(
            method="suggest_catalog",
            params={
                "endpoint": "http://example.org/catalog",
                "licence_url": "https://example.org/terms",
            },
        )
        with self.assertRaises(ChannelError):
            validate_request(obj)

    def test_suggest_catalog_credentials_refused(self):
        obj = request(
            method="suggest_catalog",
            params={
                "endpoint": "https://user:pass@example.org/catalog",
                "licence_url": "https://example.org/terms",
            },
        )
        with self.assertRaises(ChannelError):
            validate_request(obj)

    def test_request_promotion_schema(self):
        obj = request(
            method="request_promotion",
            params={
                "node_id": "synthetic-agent-01",
                "function": "associative",
                "depth": 1,
                "evidence": {"checks": ["f2-a"]},
            },
        )
        self.assertEqual(validate_request(obj), obj)

    def test_request_promotion_extra_field_refused(self):
        obj = request(
            method="request_promotion",
            params={
                "node_id": "synthetic-agent-01",
                "function": "associative",
                "depth": 1,
                "evidence": {},
                "admit_now": True,
            },
        )
        with self.assertRaises(ChannelError):
            validate_request(obj)


if __name__ == "__main__":
    unittest.main()


# --------------------------------------------------------------------- F2-B
import socket

from sik.crypto import HAVE_ED25519, Ed25519Root, ed25519_keypair, envelope
from transport.agent_channel import FixtureNode, SessionServer
from transport.agent_client import sign_request, sign_session

SYSTEM_ID = "sik-test-instance"


@unittest.skipUnless(HAVE_ED25519, "F2-B requires the isolated venv (D-F2-4)")
class TestSessionF2B(unittest.TestCase):
    def setUp(self):
        self.node_priv, self.node_pub = ed25519_keypair()
        self.inst_priv, self.inst_pub = ed25519_keypair()
        self.node = FixtureNode(
            node_id="synthetic-agent-01",
            public_key=self.node_pub,
            status="member",
            depth=1,
            capability_ids=("cap-1",),
        )
        self.server = SessionServer(
            {self.node.node_id: self.node},
            system_id=SYSTEM_ID,
            profile_sha256="a" * 64,
            ledger_head="b" * 64,
            kernel_instance_id="kernel-test-1",
            instance_private_key=self.inst_priv,
        )
        self.now = 10_000

    def handshake(self, hello_obj=None, binding="socketpair-test", now=None):
        hello_obj = hello_obj or hello()
        challenge = self.server.hello(
            hello_obj, channel_binding=binding, now=self.now if now is None else now
        )
        signed = sign_session(
            self.node_priv,
            system_id=SYSTEM_ID,
            hello=hello_obj,
            challenge=challenge,
            channel_binding=binding,
        )
        return hello_obj, challenge, signed

    def open_session(self):
        _, _, signed = self.handshake()
        return self.server.authenticate(signed, now=self.now)

    def signed_request(self, session_id, **overrides):
        req = request(session_id=session_id, issued_at=self.now, expires_at=self.now + 60)
        req.update(overrides)
        return sign_request(self.node_priv, system_id=SYSTEM_ID, request=req)

    def test_handshake_valid_receipt_verifiable(self):
        receipt = self.open_session()
        self.assertEqual(receipt["depth"], 1)
        self.assertEqual(receipt["capability_ids"], ["cap-1"])
        body = {k: v for k, v in receipt.items() if k != "signature"}
        signed = envelope("agent_session_receipt", SYSTEM_ID, receipt["session_id"], body)
        self.assertTrue(Ed25519Root(self.inst_pub).verify(signed, receipt["signature"]))

    def test_socketpair_frame_roundtrip(self):
        left, right = socket.socketpair()
        try:
            left.sendall(encode_frame(hello()))
            frames = FrameDecoder().feed(right.recv(65536))
            self.assertEqual(frames, [hello()])
        finally:
            left.close()
            right.close()

    def test_case1_candidate_revoked_nonassociative_epoch(self):
        for mutate in (
            lambda n: setattr(n, "status", "candidate"),
            lambda n: setattr(n, "status", "revoked"),
            lambda n: setattr(n, "function", "perception"),
            lambda n: setattr(n, "key_epoch", 1),
        ):
            self.setUp()
            mutate(self.node)
            with self.assertRaises(ChannelError) as ctx:
                self.server.hello(hello(), channel_binding="socketpair-test", now=self.now)
            self.assertEqual(ctx.exception.code, "unauthenticated")

    def test_case2_signature_outside_context_refused(self):
        _, challenge, signed = self.handshake()
        signed["ledger_head"] = "c" * 64
        with self.assertRaises(ChannelError):
            self.server.authenticate(signed, now=self.now)

    def test_case2_replay_handshake_refused(self):
        _, _, signed = self.handshake()
        self.server.authenticate(signed, now=self.now)
        with self.assertRaises(ChannelError) as ctx:
            self.server.authenticate(signed, now=self.now)
        self.assertEqual(ctx.exception.code, "replay")

    def test_wrong_key_signature_refused(self):
        hello_obj, challenge, _ = self.handshake()
        other_priv, _ = ed25519_keypair()
        signed = sign_session(
            other_priv, system_id=SYSTEM_ID, hello=hello_obj,
            challenge=challenge, channel_binding="socketpair-test",
        )
        with self.assertRaises(ChannelError):
            self.server.authenticate(signed, now=self.now)

    def test_one_active_session_per_node(self):
        self.open_session()
        with self.assertRaises(ChannelError) as ctx:
            self.server.hello(hello(), channel_binding="socketpair-test", now=self.now)
        self.assertEqual(ctx.exception.code, "rate_limited")

    def test_session_after_expiry(self):
        self.open_session()
        later = self.now + 901
        _, _, signed = self.handshake(now=later)
        receipt = self.server.authenticate(signed, now=later)
        self.assertEqual(receipt["expires_at"], later + 900)

    def test_case7_rotation_invalidates_session(self):
        receipt = self.open_session()
        self.node.key_epoch = 1
        self.server.invalidate_node(self.node.node_id)
        req = self.signed_request(receipt["session_id"])
        with self.assertRaises(ChannelError):
            self.server.verify_request(req, now=self.now)

    def test_request_ok_then_case3_replay(self):
        receipt = self.open_session()
        req = self.signed_request(receipt["session_id"])
        self.assertTrue(self.server.verify_request(req, now=self.now)["ok"])
        with self.assertRaises(ChannelError) as ctx:
            self.server.verify_request(req, now=self.now)
        self.assertEqual(ctx.exception.code, "replay")

    def test_case3_request_id_reused_different_params(self):
        receipt = self.open_session()
        self.server.verify_request(self.signed_request(receipt["session_id"]), now=self.now)
        other = self.signed_request(
            receipt["session_id"], seq=2, method="view_map", params={}
        )
        with self.assertRaises(ChannelError) as ctx:
            self.server.verify_request(other, now=self.now)
        self.assertEqual(ctx.exception.code, "replay")

    def test_case3_seq_not_monotonic(self):
        receipt = self.open_session()
        req = self.signed_request(receipt["session_id"], seq=2)
        with self.assertRaises(ChannelError) as ctx:
            self.server.verify_request(req, now=self.now)
        self.assertEqual(ctx.exception.code, "replay")

    def test_method_not_granted_in_session(self):
        receipt = self.open_session()
        req = self.signed_request(
            receipt["session_id"], method="propose",
            params={"proposal": {}}, capability_id="cap-1",
        )
        with self.assertRaises(ChannelError) as ctx:
            self.server.verify_request(req, now=self.now)
        self.assertEqual(ctx.exception.code, "method_not_allowed")


# --------------------------------------------------------------------- F2-C
from sik import Function, Kernel, Node, Provenance, SelfRecord, TrustPolicy
from transport.agent_channel import DispatchServer

ALL_METHODS = ["guide", "view_map", "propose", "suggest_catalog", "request_promotion"]


@unittest.skipUnless(HAVE_ED25519, "F2-C requires the isolated venv (D-F2-4)")
class TestDispatchF2C(unittest.TestCase):
    def setUp(self):
        policy = TrustPolicy()
        schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
        record = SelfRecord("q_speace", 1, schema, policy.policy_hash())
        self.kernel = Kernel(record, b"root-test", policy, kernel_secret=b"secret-test", now=0)
        # Declared P3-attested fixture, only to exercise propose at d2.
        self.kernel.register(
            Node("synthetic-agent-01", "tls://synthetic.local", Provenance.P3,
                 Function.ASSOCIATIVE, attested=True), 0)
        self.caps = {}
        t = 0
        node = self.kernel.registry.get("synthetic-agent-01")
        for depth in (0, 1, 2):
            t += policy.dwell.get(depth, 0)
            if depth >= 1:
                node.observed_function = Function.ASSOCIATIVE
            for cap in self.kernel.admit("synthetic-agent-01", Function.ASSOCIATIVE, depth, t):
                self.caps[cap.action] = cap
        self.now = t + 10
        self.node_priv, node_pub = ed25519_keypair()
        inst_priv, self.inst_pub = ed25519_keypair()
        fixture = FixtureNode(
            node_id="synthetic-agent-01", public_key=node_pub, status="member",
            depth=2, capability_ids=(self.caps["propose_to_cognition"].cap_id,),
        )
        self.sessions = SessionServer(
            {fixture.node_id: fixture}, system_id=SYSTEM_ID,
            profile_sha256="a" * 64, ledger_head="b" * 64,
            kernel_instance_id="kernel-test-1", instance_private_key=inst_priv,
        )
        self.dispatcher = DispatchServer(
            self.sessions, self.kernel, list(self.caps.values()))
        hello_obj = hello(requested_methods=ALL_METHODS)
        challenge = self.sessions.hello(
            hello_obj, channel_binding="socketpair-test", now=self.now)
        signed = sign_session(
            self.node_priv, system_id=SYSTEM_ID, hello=hello_obj,
            challenge=challenge, channel_binding="socketpair-test")
        self.receipt = self.sessions.authenticate(signed, now=self.now)
        self.seq = 0

    def call(self, method, params=None, **overrides):
        self.seq += 1
        req = request(
            session_id=self.receipt["session_id"], seq=self.seq,
            request_id=f"req-{self.seq}", issued_at=self.now,
            expires_at=self.now + 60, method=method, params=params or {})
        req.update(overrides)
        signed = sign_request(self.node_priv, system_id=SYSTEM_ID, request=req)
        return self.dispatcher.dispatch(signed, now=self.now)

    def test_guide_and_view_map(self):
        guide = self.call("guide")
        self.assertIn("synthetic-agent-01", guide["result"]["guide"])
        view = self.call("view_map")
        self.assertEqual(view["map_sha256"], view["result"]["map"]["map_sha256"])

    def test_propose_valid_fixture_d2(self):
        cap_id = self.caps["propose_to_cognition"].cap_id
        resp = self.call("propose", {"proposal": {"x": 1}}, capability_id=cap_id)
        self.assertTrue(resp.get("result", {}).get("proposed"), resp)
        self.assertIn("entry_hash", resp)
        self.assertNotIn(self.caps["propose_to_cognition"].signature, str(resp))

    def test_suggest_and_promotion_are_notes_only(self):
        before = self.kernel.registry.get("synthetic-agent-01").depth
        resp = self.call("suggest_catalog", {
            "endpoint": "https://example.org/catalog",
            "licence_url": "https://example.org/terms"})
        self.assertTrue(resp["result"]["accepted_for_review"])
        resp = self.call("request_promotion", {
            "node_id": "synthetic-agent-01", "function": "associative",
            "depth": 3, "evidence": {"checks": []}})
        self.assertTrue(resp["result"]["noted"])
        self.assertEqual(self.kernel.registry.get("synthetic-agent-01").depth, before)

    def test_case5_propose_unknown_capability(self):
        with self.assertRaises(ChannelError) as ctx:
            self.call("propose", {"proposal": {}}, capability_id="cap-nope")
        self.assertEqual(ctx.exception.code, "capability_refused")

    def test_case5_propose_after_revoke(self):
        cap_id = self.caps["propose_to_cognition"].cap_id
        self.kernel.revoke("synthetic-agent-01", "test revoke", self.now)
        with self.assertRaises(ChannelError):
            self.call("propose", {"proposal": {}}, capability_id=cap_id)

    def test_case5_propose_after_quarantine_depth_drop(self):
        cap_id = self.caps["propose_to_cognition"].cap_id
        self.kernel.quarantine("synthetic-agent-01", "test quarantine", self.now)
        with self.assertRaises(ChannelError) as ctx:
            self.call("propose", {"proposal": {}}, capability_id=cap_id)
        self.assertEqual(ctx.exception.code, "capability_refused")

    def test_case6_admin_method_never_dispatches(self):
        with self.assertRaises(ChannelError) as ctx:
            self.call("revoke", {})
        self.assertEqual(ctx.exception.code, "method_not_allowed")
        self.assertEqual(
            self.kernel.registry.get("synthetic-agent-01").status.value, "member")


# --------------------------------------------------------------------- F2-D
from transport.agent_channel import RateLimiter, SecurityLog


@unittest.skipUnless(HAVE_ED25519, "F2-D requires the isolated venv (D-F2-4)")
class TestLimitsF2D(unittest.TestCase):
    setUp = TestSessionF2B.setUp
    handshake = TestSessionF2B.handshake
    open_session = TestSessionF2B.open_session
    signed_request = TestSessionF2B.signed_request
    def test_case8_handshake_flood_limited_and_logged(self):
        limited = 0
        for _ in range(30):
            try:
                self.server.hello(hello(node_id="ghost"), channel_binding="peer-x", now=self.now)
            except ChannelError as exc:
                if exc.code == "rate_limited":
                    limited += 1
        self.assertGreater(limited, 0)
        self.assertTrue(self.server.security_log.verify_chain())
        self.assertLessEqual(len(self.server.security_log.events), 30)

    def test_case8_request_flood_limited_seq_preserved(self):
        receipt = self.open_session()
        ok = 0
        for seq in range(1, 80):
            req = self.signed_request(receipt["session_id"], seq=seq,
                                      request_id=f"flood-{seq}")
            try:
                self.server.verify_request(req, now=self.now)
                ok += 1
            except ChannelError as exc:
                self.assertEqual(exc.code, "rate_limited")
                break
        self.assertEqual(ok, 60)
        # After the window the preserved seq is accepted: kernel responsive.
        req = self.signed_request(receipt["session_id"], seq=61,
                                  request_id="flood-61",
                                  issued_at=self.now + 61, expires_at=self.now + 120)
        self.assertTrue(self.server.verify_request(req, now=self.now + 61)["ok"])

    def test_case17_no_renewal_method_on_agent_surface(self):
        receipt = self.open_session()
        req = self.signed_request(receipt["session_id"], method="renew_capability")
        with self.assertRaises(ChannelError) as ctx:
            self.server.verify_request(req, now=self.now)
        self.assertEqual(ctx.exception.code, "method_not_allowed")

    def test_security_log_sampling_and_cap(self):
        log = SecurityLog(max_events=5, sample_per_window=3)
        for _ in range(50):
            log.record("handshake", "unauthenticated", 1000, "ghost")
        self.assertEqual(len(log.events), 3)
        self.assertEqual(log.dropped, 47)
        self.assertTrue(log.verify_chain())

    def test_rate_limiter_window_recovery(self):
        limiter = RateLimiter(2)
        self.assertTrue(limiter.allow("k", 0))
        self.assertTrue(limiter.allow("k", 1))
        self.assertFalse(limiter.allow("k", 2))
        self.assertTrue(limiter.allow("k", 61))


# --------------------------------------------------------------------- F2-E
import hashlib
import os
import socket
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

SERVER_RUNNER = '''
import sys, time
sys.path.insert(0, sys.argv[1])
from pathlib import Path
from sik import Function, Kernel, Node, Provenance, SelfRecord, TrustPolicy
from sik.crypto import ed25519_keypair
from transport.agent_channel import (DispatchServer, FixtureNode, SessionServer,
                                     serve_unix_socket)
sock_path, pub_hex = sys.argv[2], Path(sys.argv[3]).read_text().strip()
policy = TrustPolicy()
schema = {f.value: {"max_depth": 3, "max_nodes": 10} for f in Function}
record = SelfRecord("q_speace", 1, schema, policy.policy_hash())
kernel = Kernel(record, b"root-test", policy, kernel_secret=b"secret-test", now=0)
kernel.register(Node("synthetic-agent-01", "tls://synthetic.local", Provenance.P3,
                     Function.ASSOCIATIVE, attested=True), 0)
caps, t = {}, int(time.time()) - 9 * 86400
node = kernel.registry.get("synthetic-agent-01")
for depth in (0, 1, 2):
    t += policy.dwell.get(depth, 0)
    if depth >= 1:
        node.observed_function = Function.ASSOCIATIVE
    for cap in kernel.admit("synthetic-agent-01", Function.ASSOCIATIVE, depth, t):
        caps[cap.action] = cap
inst_priv, _ = ed25519_keypair()
fixture = FixtureNode(node_id="synthetic-agent-01",
                      public_key=bytes.fromhex(pub_hex), status="member", depth=2,
                      capability_ids=(caps["propose_to_cognition"].cap_id,))
sessions = SessionServer({fixture.node_id: fixture}, system_id="sik-test-instance",
                         profile_sha256="a" * 64, ledger_head="b" * 64,
                         kernel_instance_id="kernel-test-1",
                         instance_private_key=inst_priv)
dispatcher = DispatchServer(sessions, kernel, list(caps.values()))
Path(sys.argv[4]).write_text(caps["propose_to_cognition"].cap_id)
serve_unix_socket(sock_path, sessions, dispatcher, max_connections=1, timeout=5)
'''


@unittest.skipUnless(HAVE_ED25519, "F2-E requires the isolated venv (D-F2-4)")
class TestUnixSocketF2E(unittest.TestCase):
    def test_two_process_full_cycle_and_hygiene(self):
        from transport.agent_channel import FrameDecoder, encode_frame
        node_priv, node_pub = ed25519_keypair()
        with tempfile.TemporaryDirectory() as tmp:
            os.chmod(tmp, 0o700)
            sock_path = os.path.join(tmp, "agent.sock")
            pub_file = os.path.join(tmp, "node.pub")
            cap_file = os.path.join(tmp, "cap.id")
            runner = os.path.join(tmp, "runner.py")
            Path(runner).write_text(SERVER_RUNNER)
            fd = os.open(pub_file, os.O_WRONLY | os.O_CREAT, 0o600)
            os.write(fd, node_pub.hex().encode()); os.close(fd)
            repo = str(Path(__file__).resolve().parent.parent)
            proc = subprocess.Popen(
                [sys.executable, runner, repo, sock_path, pub_file, cap_file])
            try:
                for _ in range(100):
                    if os.path.exists(sock_path) and os.path.exists(cap_file):
                        break
                    time.sleep(0.05)
                self.assertTrue(os.path.exists(sock_path))
                self.assertEqual(stat.S_IMODE(os.stat(sock_path).st_mode), 0o600)
                binding = "unix:" + hashlib.sha256(sock_path.encode()).hexdigest()[:16]
                cap_id = Path(cap_file).read_text().strip()
                now = int(time.time())
                decoder = FrameDecoder()
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
                    conn.settimeout(5)
                    conn.connect(sock_path)
                    def rpc(obj):
                        conn.sendall(encode_frame(obj))
                        while True:
                            frames = decoder.feed(conn.recv(65536))
                            if frames:
                                return frames[0]
                    hello_obj = hello(requested_methods=ALL_METHODS)
                    challenge = rpc(hello_obj)
                    signed = sign_session(node_priv, system_id=SYSTEM_ID,
                                          hello=hello_obj, challenge=challenge,
                                          channel_binding=binding)
                    receipt = rpc(signed)
                    self.assertEqual(receipt["depth"], 2)
                    seq = 0
                    def call(method, params=None, **over):
                        nonlocal seq
                        seq += 1
                        req = request(session_id=receipt["session_id"], seq=seq,
                                      request_id=f"e2e-{seq}", issued_at=now,
                                      expires_at=now + 120, method=method,
                                      params=params or {})
                        req.update(over)
                        return rpc(sign_request(node_priv, system_id=SYSTEM_ID,
                                                request=req))
                    self.assertIn("synthetic-agent-01", call("guide")["result"]["guide"])
                    self.assertTrue(call("view_map")["ok"])
                    resp = call("propose", {"proposal": {"x": 1}}, capability_id=cap_id)
                    self.assertTrue(resp.get("result", {}).get("proposed"), resp)
                    self.assertTrue(call("suggest_catalog", {
                        "endpoint": "https://example.org/c",
                        "licence_url": "https://example.org/t"})["ok"])
                    self.assertTrue(call("request_promotion", {
                        "node_id": "synthetic-agent-01", "function": "associative",
                        "depth": 3, "evidence": {}})["ok"])
                    bad = call("revoke", {})
                    self.assertEqual(bad["code"], "method_not_allowed")
                proc.wait(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.kill(); proc.wait()
            self.assertFalse(os.path.exists(sock_path))
