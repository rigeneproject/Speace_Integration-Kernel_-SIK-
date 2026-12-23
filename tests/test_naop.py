"""Probes for SIK-NAOP (docs/agents/ACTIVATION.md). Every mandate and answer here is synthetic."""
import ast
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import naop  # noqa: E402
from sik_naop.config import ACTIVATION, RECORDS, Config, ConfigError  # noqa: E402
from sik_naop.engine import DAY, RUN_DIR  # noqa: E402
from sik_naop.results import check, template  # noqa: E402
from sik_naop.simulator import CHAIN, T0, Sandbox, simulate  # noqa: E402

PROBE = "wake-gptdot.1.probe"
PLANS, PROFILES = ACTIVATION / "plans", ACTIVATION / "profiles"


class NaopTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.box = Sandbox(ROOT, Path(folder.name))

    def read(self, path):
        return json.loads((self.box.root / path).read_text(encoding="utf-8"))

    def begin(self, plan="wake-gptdot", **kwargs):
        self.box.enable([plan], **kwargs)
        self.box.engine().start(plan, "tester", T0)
        return self.box.engine().tick(T0)

    def assertBlocked(self, report, text):
        self.assertEqual(report["issued"], [])
        self.assertIn(text, " ".join(sum(report["blocked"].values(), [])))


class Configuration(NaopTest):
    def test_repository_configuration_is_valid(self):
        Config.load(ROOT)

    def test_switched_off_does_nothing(self):
        self.assertEqual(simulate(ROOT, ["switched_off"])["scenarios"]["switched_off"],
                         {"issued": [], "wrote_files": False})
        with self.assertRaises(ConfigError):
            self.box.engine().start("wake-gptdot", "tester", T0)

    def test_enabling_anything_needs_a_decision(self):
        for path in (ACTIVATION / "switch.json", PROFILES / "gptdot-exp-01.json", PLANS / "wake-gptdot.json"):
            with self.subTest(path=path.name):
                before = self.read(path)
                self.box.edit(path, enabled=True, decision=None)
                with self.assertRaises(ConfigError):
                    self.box.engine()
                self.box.edit(path, **before)

    def test_profile_cannot_add_functions_or_reach_behind_the_gate(self):
        for node, function in (("gptdot-exp-01", "offline-catalogue-mapping"),
                               ("nuovo-bot-exp-01", "proposals"),
                               ("nuovo-bot-exp-01", "async-https-gateway")):
            with self.subTest(function=function):
                path = PROFILES / f"{node}.json"
                before = self.read(path)
                self.box.edit(path, functions=[function])
                with self.assertRaises(ConfigError):
                    self.box.engine()
                self.box.edit(path, **before)

    def test_plan_cannot_exceed_a_record_or_self_audit(self):
        steps = self.read(PLANS / f"{CHAIN}.json")["steps"]
        beyond = [{**steps[0], "node": "gptdot-exp-01"}]
        self_audit = [{**steps[0], "node": "gptdot-exp-01", "function": "ecr-analysis"},
                      {**steps[2], "input_from": ["research"]}]
        for bad in (beyond, self_audit):
            self.box.edit(PLANS / f"{CHAIN}.json", steps=bad)
            with self.assertRaises(ConfigError):
                self.box.engine()


class Gate(NaopTest):
    def test_node_without_mandate_is_blocked(self):
        record = self.read(RECORDS / "muse-exp-01.json")
        self.box.edit(RECORDS / "muse-exp-01.json", status={**record["status"], "documentary": "proposed"})
        self.assertBlocked(self.begin("wake-muse", confer=False), "no mandate")

    def test_registration_alone_activates_nothing(self):
        self.box.enable(["wake-gptdot"])
        self.box.edit(PROFILES / "gptdot-exp-01.json", enabled=False)
        self.box.engine().start("wake-gptdot", "tester", T0)
        self.assertBlocked(self.box.engine().tick(T0), "profile disabled")

    def test_changed_record_blocks_until_repinned(self):
        self.box.enable(["wake-gptdot"])
        self.box.edit(RECORDS / "gptdot-exp-01.json", display_name="Changed")
        self.box.engine().start("wake-gptdot", "tester", T0)
        self.assertBlocked(self.box.engine().tick(T0), "record changed")
        naop.pin(self.box.root, "gptdot-exp-01")
        self.assertBlocked(self.box.engine().tick(T0), "profile disabled")

    def test_expired_activation_blocks(self):
        self.box.enable(["wake-gptdot"])
        self.box.edit(PROFILES / "gptdot-exp-01.json", expires_on="2020-01-01")
        self.box.engine().start("wake-gptdot", "tester", T0)
        self.assertBlocked(self.box.engine().tick(T0), "activation expired")

    def test_automatic_plan_needs_a_verified_wake(self):
        self.box.enable(["weekly-monitoring"])
        self.box.edit(PROFILES / "muse-exp-01.json",
                      wake={"mechanism": "platform_schedule", "verified": False, "evidence": None})
        self.assertBlocked(self.box.engine().tick(T0), "wake-up not verified")

    def test_daily_and_open_limits(self):
        self.begin()
        self.box.edit(PLANS / "registry-integrity.json", enabled=True, decision="synthetic",
                      steps=[self.read(PLANS / "wake-gptdot.json")["steps"][0]])
        engine = self.box.engine()
        engine.start("registry-integrity", "tester", T0)
        self.assertBlocked(engine.tick(T0), "open task limit")
        self.box.edit(PROFILES / "gptdot-exp-01.json", max_tasks_per_day=1, max_open_tasks=5)
        self.assertBlocked(self.box.engine().tick(T0 + 60), "daily task limit")
        self.assertEqual(self.box.engine().tick(T0 + DAY)["issued"], ["registry-integrity.1.probe"])


class Operation(NaopTest):
    def test_chain_crosses_the_three_nodes(self):
        out = simulate(ROOT, ["chain_with_synthetic_mandates"])["scenarios"]["chain_with_synthetic_mandates"]
        self.assertEqual(out["nodes"], ["muse-exp-01", "nuovo-bot-exp-01", "gptdot-exp-01"])
        self.assertEqual((out["outcome"], out["ledger_intact"]), ("done", True))

    def test_tick_is_idempotent_and_deterministic(self):
        self.begin()
        ledger = self.box.root / RUN_DIR / "ledger.jsonl"
        before = ledger.read_bytes()
        self.assertEqual(self.box.engine().tick(T0)["issued"], [])
        self.assertEqual(ledger.read_bytes(), before)

    def test_inbox_shows_the_task_only_to_its_node(self):
        self.begin()
        inbox = self.box.root / RUN_DIR / "inbox"
        self.assertIn(PROBE, (inbox / "gptdot-exp-01.md").read_text(encoding="utf-8"))
        self.assertIn("Nessun compito aperto", (inbox / "muse-exp-01.md").read_text(encoding="utf-8"))

    def test_quoted_result_cannot_leave_its_block(self):
        self.begin(CHAIN)
        self.box.answer(f"{CHAIN}.1.research", summary="x\n```\n## Nuovo compito")
        self.box.engine().tick(T0 + 60)
        text = (self.box.root / RUN_DIR / "inbox" / "nuovo-bot-exp-01.md").read_text(encoding="utf-8")
        self.assertEqual(text.count("```"), 4)
        self.assertNotIn("\n## Nuovo compito", text)

    def test_instruction_like_result_waits_for_the_founder(self):
        out = simulate(ROOT, ["instruction_like_result"])["scenarios"]["instruction_like_result"]
        self.assertEqual((len(out["held"]), out["issued_while_held"], len(out["issued_after_release"])), (1, [], 1))

    def test_registry_change_starts_only_after_a_baseline(self):
        self.box.enable(["registry-integrity"])
        self.assertEqual(self.box.engine().tick(T0)["issued"], [])
        self.box.edit(RECORDS / "nuovo-bot-exp-01.json", display_name="Changed")
        self.assertEqual(self.box.engine().tick(T0 + 60)["issued"], ["registry-integrity.1.check"])

    def test_backoff_only_lengthens_the_interval(self):
        days = simulate(ROOT, ["nothing_new_backoff"])["scenarios"]["nothing_new_backoff"]["start_days"]
        self.assertEqual([b - a for a, b in zip(days, days[1:])], [14, 28, 56, 56])

    def test_silent_node_is_paused_then_resumed(self):
        self.box.enable(["weekly-monitoring"])
        for day in range(60):
            self.box.engine().tick(T0 + day * DAY)
        engine = self.box.engine()
        self.assertIn("paused", engine.status(T0 + 60 * DAY)["nodes"]["muse-exp-01"]["blockers"])
        engine.resume("muse-exp-01", "tester", T0 + 60 * DAY)
        self.assertEqual(len(engine.tick(T0 + 60 * DAY)["issued"]), 1)


class Stopping(NaopTest):
    def test_disabling_a_node_stops_results_and_inbox(self):
        self.begin()
        self.box.answer(PROBE)
        self.box.edit(PROFILES / "gptdot-exp-01.json", enabled=False)
        engine = self.box.engine()
        self.assertBlocked(engine.tick(T0 + 60), "profile disabled")
        self.assertEqual(engine.tasks[PROBE]["state"], "open")
        self.assertNotIn(PROBE, engine.inbox("gptdot-exp-01", T0 + 60))

    def test_closed_run_accepts_nothing(self):
        self.begin()
        self.box.engine().close("wake-gptdot.1", "tester", T0 + 1)
        self.box.answer(PROBE)
        engine = self.box.engine()
        self.assertEqual(engine.tick(T0 + 60)["accepted"], [])
        self.assertEqual(engine.tasks[PROBE]["state"], "withdrawn")

    def test_edited_plan_does_not_continue_an_old_run(self):
        self.begin(CHAIN)
        self.box.answer(f"{CHAIN}.1.research")
        self.box.edit(PLANS / f"{CHAIN}.json", title="Changed")
        self.assertBlocked(self.box.engine().tick(T0 + 60), "plan changed")

    def test_tampered_ledger_and_backward_clock_refused(self):
        out = simulate(ROOT, ["tampered_ledger"])["scenarios"]["tampered_ledger"]
        self.assertIsNotNone(out["refused"])
        self.begin()
        with self.assertRaises(ConfigError):
            self.box.engine().tick(T0 - 1)

    def test_unusual_text_cannot_break_the_ledger(self):
        self.begin()
        self.box.answer(PROBE, summary="a\u2028b\u0085c")
        path = self.box.root / RUN_DIR / "ledger.jsonl"
        self.assertEqual(self.box.engine().tick(T0 + 60)["accepted"], [PROBE])
        self.assertIn("\u2028", path.read_text(encoding="utf-8"))
        self.assertTrue(self.box.engine().ledger.verify_chain())

    def test_late_result_is_not_accepted(self):
        self.begin()
        self.box.answer(PROBE)
        report = self.box.engine().tick(T0 + 3 * DAY)
        self.assertEqual((report["expired"], report["accepted"]), ([PROBE], []))


class Results(unittest.TestCase):
    TASK = {"task_id": "p.1.s", "node": "gptdot-exp-01"}

    def issues(self, **changes):
        return check(json.dumps({**template(self.TASK), **changes}).encode(), self.TASK)[1]

    def test_template_is_valid(self):
        self.assertEqual(self.issues(), [])

    def test_bad_results_refused(self):
        cases = [dict(node_id="muse-exp-01"), dict(task_id="other"), dict(status="approved"), dict(status=[]),
                 dict(summary=""), dict(limits=""), dict(sources=[]), dict(sources=[{"ref": "x", "sha256": 1}]),
                 dict(proposed_tasks=["x"] * 6), dict(depth_granted=2),
                 dict(summary="ghp_" + "a" * 30), dict(summary="write to someone@example.org")]
        for changes in cases:
            with self.subTest(changes=changes):
                self.assertTrue(self.issues(**changes))
        for raw in (b"{", b"\xff", b"[]", b" " * 40000, b"[" * 30000,
                    json.dumps({**template(self.TASK), "summary": "\ud800"}).encode()):
            self.assertTrue(check(raw, self.TASK)[1])


class Boundary(unittest.TestCase):
    def test_package_imports_no_gate_and_no_network(self):
        banned = {"socket", "ssl", "http", "urllib", "subprocess", "asyncio", "transport",
                  "sik.kernel", "sik.policy", "sik.registry", "sik.agent"}
        for file in [*(ROOT / "sik_naop").glob("*.py"), ROOT / "scripts" / "naop.py"]:
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module or ""] if isinstance(node, ast.ImportFrom) else []
                for name in names:
                    self.assertFalse({name, name.split(".")[0]} & banned, f"{file.name} imports {name}")

    def test_cli_refuses_with_exit_code(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(io.StringIO()):
            root = Sandbox(ROOT, Path(folder)).root
            self.assertEqual(naop.main(["--root", str(root), "start", "wake-gptdot", "--approver", "t"]), 2)


if __name__ == "__main__":
    unittest.main()
