"""Probes for SIK-NAOP (docs/agents/ACTIVATION.md). Every mandate and answer here is synthetic."""
import ast
import contextlib
import hashlib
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
from sik_naop.engine import DAY, MERGED_AT_SKEW_SECONDS, RUN_DIR, Engine, RunLedger  # noqa: E402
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
        self.box.engine().start(plan, "synthetic", T0)
        return self.box.engine().tick(T0)

    def assertBlocked(self, report, text):
        self.assertEqual(report["issued"], [])
        self.assertIn(text, " ".join(sum(report["blocked"].values(), [])))


class Configuration(NaopTest):
    def test_sandbox_does_not_inherit_the_live_plan_deadline(self):
        path = PLANS / "wake-muse.json"
        self.box.edit(path, expires_on="2000-01-01")
        original = (self.box.root / path).read_bytes()
        with tempfile.TemporaryDirectory() as folder:
            copy = Sandbox(self.box.root, Path(folder))
            copy.enable(["wake-muse"])
            self.assertIsNone(copy.engine().config.plans["wake-muse"]["expires_on"])
            copy.engine().start("wake-muse", "synthetic", T0)
        self.assertEqual((self.box.root / path).read_bytes(), original)

    def test_repository_configuration_is_valid(self):
        Config.load(ROOT)

    def test_switched_off_does_nothing(self):
        self.assertEqual(simulate(ROOT, ["switched_off"])["scenarios"]["switched_off"],
                         {"issued": [], "wrote_files": False})
        with self.assertRaises(ConfigError):
            self.box.engine().start("wake-gptdot", "synthetic", T0)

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


class Decisions(NaopTest):
    """Slice A: bound founder decisions and structured wake (D-NAOP2-3/4)."""

    def decisions(self):
        return self.read(ACTIVATION / "decisions.json")

    def write_decisions(self, obj):
        path = self.box.root / ACTIVATION / "decisions.json"
        path.write_text(json.dumps(obj), encoding="utf-8")

    def test_decision_out_of_scope_revoked_expired_or_unbound_refused(self):
        self.box.enable(["wake-gptdot"])
        base = self.decisions()
        for mutate in (
                lambda d: d["decisions"][0].update(scope="plan:wake-gptdot"),
                lambda d: d["decisions"][0].update(revoked=True),
                lambda d: d["decisions"][0].update(approved_on="2020-01-01",
                                                  expires_on="2020-01-31"),
                lambda d: d["decisions"][0].update(config_sha256="0" * 64),
                lambda d: d["decisions"][0].update(approved_by="someone-else"),
                lambda d: d["decisions"][0].update(expires_on="2099-03-15")):
            obj = json.loads(json.dumps(base))
            mutate(obj)
            self.write_decisions(obj)
            with self.assertRaises(ConfigError):
                self.box.engine()
        self.write_decisions(base)
        self.box.engine()  # restored configuration loads again

    def test_human_relay_never_satisfies_automatic_plan(self):
        self.box.enable(["weekly-monitoring"])
        profile = self.read(PROFILES / "muse-exp-01.json")
        wake = {**profile["wake"], "mechanism": "human_relay"}
        self.box.edit(PROFILES / "muse-exp-01.json", wake=wake)
        self.box.refresh_decisions()
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_wake_evidence_expiry_blocks_automatic_trigger(self):
        self.box.enable(["weekly-monitoring"])
        config = self.box.engine().config
        import datetime
        blockers = config.wake_blockers("muse-exp-01", "schedule",
                                        datetime.date(2099, 2, 1))
        self.assertIn("wake evidence expired", " ".join(blockers))
        self.assertEqual(config.wake_blockers("muse-exp-01", "manual",
                                              datetime.date(2099, 2, 1)), [])

    def test_v01_configuration_and_malformed_fields_refused(self):
        self.box.edit(ACTIVATION / "switch.json", format="sik-naop-switch/0.1")
        with self.assertRaises(ConfigError):
            self.box.engine()
        self.box.edit(ACTIVATION / "switch.json", format="sik-naop-switch/0.2")
        profile = self.read(PROFILES / "gptdot-exp-01.json")
        self.box.edit(PROFILES / "gptdot-exp-01.json",
                      functions=profile["functions"] + profile["functions"][:1])
        with self.assertRaises(ConfigError):
            self.box.engine()
        self.box.edit(PROFILES / "gptdot-exp-01.json", functions=[123])
        with self.assertRaises(ConfigError):
            self.box.engine()


class Approval(NaopTest):
    """Slice B: per-hop approval, step cap, transitive self-audit (D-NAOP2-1)."""

    def test_hop_waits_for_founder_approval(self):
        self.begin(CHAIN)
        self.box.answer(f"{CHAIN}.1.research")
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual(report["issued"], [])
        self.assertEqual(report["proposed"], [f"{CHAIN}.1.mapping"])
        self.assertEqual(self.box.engine().tick(T0 + 120)["issued"], [])
        with self.assertRaises(ConfigError):
            self.box.engine().approve(f"{CHAIN}.1.mapping", "someone-else", T0 + 120)
        self.box.engine().approve(f"{CHAIN}.1.mapping", "synthetic", T0 + 120)
        self.assertEqual(self.box.engine().tick(T0 + 120)["issued"],
                         [f"{CHAIN}.1.mapping"])

    def test_scheduled_per_hop_plan_only_proposes(self):
        self.box.enable(["weekly-monitoring"])
        self.box.edit(PLANS / "weekly-monitoring.json", approval_mode="per_hop")
        self.box.refresh_decisions()
        report = self.box.engine().tick(T0)
        self.assertEqual(report["issued"], [])
        self.assertEqual(report["proposed"], ["weekly-monitoring.1.monitor"])

    def test_per_plan_needs_networking_decision(self):
        self.box.enable([CHAIN])
        self.box.edit(PLANS / f"{CHAIN}.json", approval_mode="per_plan")
        self.box.refresh_decisions()
        self.box.engine()  # synthetic networking decision registered by refresh
        obj = self.read(ACTIVATION / "decisions.json")
        for entry in obj["decisions"]:
            if entry["scope"] == f"networking:{CHAIN}":
                entry["scope"] = f"plan:{CHAIN}"
        (self.box.root / ACTIVATION / "decisions.json").write_text(
            json.dumps(obj), encoding="utf-8")
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_four_steps_refused_before_admission(self):
        self.box.enable([CHAIN])
        steps = self.read(PLANS / f"{CHAIN}.json")["steps"]
        extra = {**steps[0], "id": "extra", "input_from": []}
        self.box.edit(PLANS / f"{CHAIN}.json", steps=steps + [extra])
        self.box.refresh_decisions()
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_transitive_self_audit_refused(self):
        steps = self.read(PLANS / f"{CHAIN}.json")["steps"]
        # GPTdot produces, Muse transforms, GPTdot audits Muse: indirect self-audit.
        bad = [{**steps[0], "node": "gptdot-exp-01", "function": "ecr-analysis"},
               {**steps[0], "id": "transform", "node": "muse-exp-01",
                "input_from": ["research"]},
               {**steps[2], "input_from": ["transform"]}]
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
        self.box.engine().start("wake-gptdot", "synthetic", T0)
        self.assertBlocked(self.box.engine().tick(T0), "profile disabled")

    def test_changed_record_blocks_until_repinned(self):
        self.box.enable(["wake-gptdot"])
        self.box.edit(RECORDS / "gptdot-exp-01.json", display_name="Changed")
        self.box.engine().start("wake-gptdot", "synthetic", T0)
        self.assertBlocked(self.box.engine().tick(T0), "record changed")
        naop.pin(self.box.root, "gptdot-exp-01")
        self.assertBlocked(self.box.engine().tick(T0), "profile disabled")

    def test_expired_activation_blocks(self):
        self.box.enable(["wake-gptdot"])
        self.box.edit(PROFILES / "gptdot-exp-01.json", expires_on="2020-01-01")
        self.box.refresh_decisions()
        self.box.engine().start("wake-gptdot", "synthetic", T0)
        self.assertBlocked(self.box.engine().tick(T0), "activation expired")

    def test_automatic_plan_needs_a_verified_wake(self):
        self.box.enable(["weekly-monitoring"])
        self.box.edit(PROFILES / "muse-exp-01.json",
                      wake={"mechanism": "platform_schedule", "verified": False, "evidence": None})
        self.box.refresh_decisions()
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_daily_and_open_limits(self):
        self.begin()
        self.box.edit(PLANS / "registry-integrity.json", enabled=True, decision="synthetic",
                      steps=[self.read(PLANS / "wake-gptdot.json")["steps"][0]])
        self.box.refresh_decisions()
        engine = self.box.engine()
        engine.start("registry-integrity", "synthetic", T0)
        self.assertBlocked(engine.tick(T0), "open task limit")
        self.box.edit(PROFILES / "gptdot-exp-01.json", max_tasks_per_day=1, max_open_tasks=5)
        self.box.refresh_decisions()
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
        proposed = self.box.engine().tick(T0 + 60)["proposed"]
        self.box.engine().approve(proposed[0], "synthetic", T0 + 60)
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
        engine.resume("muse-exp-01", "synthetic", T0 + 60 * DAY)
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
        self.box.engine().close("wake-gptdot.1", "synthetic", T0 + 1)
        self.box.answer(PROBE)
        engine = self.box.engine()
        self.assertEqual(engine.tick(T0 + 60)["accepted"], [])
        self.assertEqual(engine.tasks[PROBE]["state"], "withdrawn")

    def test_edited_plan_does_not_continue_an_old_run(self):
        self.begin(CHAIN)
        self.box.answer(f"{CHAIN}.1.research")
        self.box.edit(PLANS / f"{CHAIN}.json", title="Changed")
        # v0.2: editing an enabled plan invalidates its bound decision, fail closed.
        with self.assertRaises(ConfigError):
            self.box.engine()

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


    def test_stop_empties_inbox_even_while_switched_off(self):
        self.begin()
        inbox = self.box.root / RUN_DIR / "inbox" / "gptdot-exp-01.md"
        self.assertIn(PROBE, inbox.read_text(encoding="utf-8"))
        stale = inbox.parent / "removed-node.md"
        stale.write_text(f"## `{PROBE}` old task", encoding="utf-8")
        self.box.edit(ACTIVATION / "switch.json", enabled=False)
        out = self.box.engine().stop("synthetic", T0 + 60)
        self.assertEqual(out["closed_runs"], ["wake-gptdot.1"])
        self.assertNotIn(PROBE, inbox.read_text(encoding="utf-8"))
        self.assertNotIn(PROBE, stale.read_text(encoding="utf-8"))
        engine = self.box.engine()
        self.assertEqual(engine.tasks[PROBE]["state"], "withdrawn")
        self.assertEqual(engine.tick(T0 + 120)["issued"], [])

    def test_stop_scoped_to_node_and_founder_only(self):
        self.begin()
        with self.assertRaises(ConfigError):
            self.box.engine().stop("someone-else", T0 + 60)
        out = self.box.engine().stop("synthetic", T0 + 60, node="muse-exp-01")
        self.assertEqual(out["closed_runs"], [])  # GPTdot task untouched
        out = self.box.engine().stop("synthetic", T0 + 120, node="gptdot-exp-01")
        self.assertEqual(out["closed_runs"], ["wake-gptdot.1"])

    def test_lock_refuses_second_operator_and_inbox_recovers(self):
        self.begin()
        lock = self.box.root / RUN_DIR / ".lock"
        lock.write_text("pid 999999\n", encoding="utf-8")
        with self.assertRaises(ConfigError):
            self.box.engine().tick(T0 + 60)
        lock.unlink()
        inbox = self.box.root / RUN_DIR / "inbox" / "gptdot-exp-01.md"
        inbox.unlink()  # crash between ledger append and inbox write
        self.box.engine().tick(T0 + 60)
        self.assertIn(PROBE, inbox.read_text(encoding="utf-8"))
        self.assertFalse(lock.exists())

    def test_malformed_ledger_entries_refused_with_seq(self):
        engine = self.box.engine()
        for entry in ({"seq": 7, "ts": T0, "kind": "naop_unknown", "payload": {}},
                      {"seq": 8, "ts": T0, "kind": "naop_task_expired", "payload": {}},
                      {"seq": 9, "ts": T0, "kind": "naop_task_expired",
                       "payload": {"task_id": "ghost.1.step"}}):
            with self.assertRaises(ConfigError) as caught:
                engine._apply(entry)
            self.assertIn(f"seq {entry['seq']}", str(caught.exception))


    def test_schedule_first_run_waits_for_start_at(self):
        self.box.enable(["weekly-monitoring"])
        plan = json.loads((self.box.root / PLANS / "weekly-monitoring.json").read_text())
        plan["trigger"]["start_at"] = "2027-02-01"
        (self.box.root / PLANS / "weekly-monitoring.json").write_text(json.dumps(plan))
        self.box.refresh_decisions()
        self.assertEqual(self.box.engine().tick(T0)["issued"], [])
        self.assertEqual(self.box.engine().runs, {})

    def test_registry_change_baseline_only_when_enabled(self):
        self.box.enable(["registry-integrity"])
        engine = self.box.engine()
        engine.tick(T0)  # baseline, no run
        self.assertEqual(engine.runs, {})
        record = json.loads((self.box.root / RECORDS / "muse-exp-01.json").read_text())
        record["display_name"] = "Muse renamed"
        (self.box.root / RECORDS / "muse-exp-01.json").write_text(json.dumps(record))
        # profile pin now stale, but the registry check may still report it
        report = self.box.engine().tick(T0 + 60)
        self.assertIn("registry-integrity.1", self.box.engine().runs)

    def test_manual_limit_counts_stopped_run_and_reloads_under_lock(self):
        plan = "wake-muse"
        self.box.enable([plan])
        path = PLANS / "wake-muse.json"
        self.box.edit(path, max_runs=1)
        self.box.refresh_decisions()
        stale = self.box.engine()
        self.assertEqual(self.box.engine().start(plan, "synthetic", T0), "wake-muse.1")
        self.box.engine().stop("synthetic", T0 + 1, plan=plan)
        folder = self.box.root / RUN_DIR
        before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
        with self.assertRaisesRegex(ConfigError, "max_runs"):
            stale.start(plan, "synthetic", T0 + 2)
        self.assertEqual(before, {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()})
        self.box.edit(path, max_runs=2)
        self.box.refresh_decisions()
        self.assertEqual(stale.start(plan, "synthetic", T0 + 3), "wake-muse.2")
        task = "wake-muse.2.probe"
        self.assertEqual(stale.tick(T0 + 3)["issued"], [task])
        self.box.answer(task)
        self.assertEqual(self.box.engine().tick(T0 + 90)["accepted"], [task])
        self.assertFalse(self.box.engine().runs["wake-muse.2"]["open"])
        with self.assertRaisesRegex(ConfigError, "max_runs"):
            self.box.engine().start(plan, "synthetic", T0 + 100)

    def test_manual_expiry_inclusive_and_unlimited_per_plan(self):
        self.box.enable(["wake-muse", "wake-gptdot"])
        self.box.edit(PLANS / "wake-muse.json", expires_on="2000-01-01")
        self.box.edit(PLANS / "wake-gptdot.json", max_runs=None)
        self.box.refresh_decisions()
        with self.assertRaisesRegex(ConfigError, "expired"):
            self.box.engine().start("wake-muse", "synthetic", T0)
        self.assertFalse(self.box.engine().runs)
        for i in range(2):
            engine = self.box.engine()
            engine.start("wake-gptdot", "synthetic", T0 + i)
            engine.stop("synthetic", T0 + i, plan="wake-gptdot")
        import datetime
        today = datetime.datetime.fromtimestamp(T0, datetime.timezone.utc).date().isoformat()
        self.box.edit(PLANS / "wake-muse.json", expires_on=today, max_runs=1)
        self.box.refresh_decisions()
        self.assertEqual(self.box.engine().start("wake-muse", "synthetic", T0 + 2), "wake-muse.1")

    def test_max_runs_and_plan_expiry(self):
        self.box.enable(["weekly-monitoring"])
        plan = json.loads((self.box.root / PLANS / "weekly-monitoring.json").read_text())
        plan["max_runs"] = 1
        (self.box.root / PLANS / "weekly-monitoring.json").write_text(json.dumps(plan))
        self.box.refresh_decisions()
        self.box.engine().tick(T0)
        self.box.answer("weekly-monitoring.1.monitor", status="nothing_new")
        self.box.engine().tick(T0 + 60)
        self.box.engine().tick(T0 + 60 * DAY)
        self.assertEqual(len(self.box.engine().runs), 1)

    def test_status_distinguishes_configured_enabled_operational(self):
        status = self.box.engine().status(T0)["nodes"]["gptdot-exp-01"]
        self.assertTrue(status["configured"])
        self.assertFalse(status["enabled"])
        self.assertFalse(status["operational"])
        self.assertFalse(status["wake_verified"])

    def test_merged_in_time_result_accepted_even_if_tick_is_late(self):
        self.begin()
        self.box.answer(PROBE)  # synthetic provenance: merged 60s after issue
        report = self.box.engine().tick(T0 + 3 * DAY)
        self.assertEqual((report["expired"], report["accepted"]), ([], [PROBE]))

    def test_result_without_provenance_ignored_and_signalled(self):
        self.begin()
        self.box.answer(PROBE)
        (self.box.root / RUN_DIR / "results" / f"{PROBE}.provenance.json").unlink()
        report = self.box.engine().tick(T0 + 4 * DAY)  # past TTL, still no strike
        self.assertEqual(report["unprovenanced"], [PROBE])
        self.assertEqual(report["expired"], [])
        engine = self.box.engine()
        self.assertEqual(engine.tasks[PROBE]["state"], "open")
        self.assertEqual(engine.strikes, {})

    def test_result_merged_late_expires(self):
        self.begin()
        self.box.answer(PROBE)
        self.box.engine().record_provenance(PROBE, 1, "a" * 40, T0 + 3 * DAY,
                                            "synthetic", T0 + 3 * DAY)
        report = self.box.engine().tick(T0 + 3 * DAY)
        self.assertEqual((report["expired"], report["accepted"]), ([PROBE], []))

    def test_result_not_collected_while_plan_disabled(self):
        self.begin()
        self.box.answer(PROBE)
        self.box.edit(PLANS / "wake-gptdot.json", enabled=False)
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual(report["accepted"], [])
        self.assertIn("wake-gptdot.1", report["blocked"])

    def test_strikes_are_per_function_and_done_clears(self):
        self.box.enable(["weekly-monitoring"])
        engine = self.box.engine()
        engine._apply({"seq": 0, "ts": T0, "kind": "naop_run_started", "payload": {
            "run_id": "x.1", "plan_id": "weekly-monitoring", "trigger": "schedule",
            "approver": None, "plan_sha256": "0" * 64}})
        for i in range(3):
            tid = f"x.1.t{i}"
            engine.tasks[tid] = {"task_id": tid, "run_id": "x.1", "node": "muse-exp-01",
                                 "function": "scheduled-documentary-monitoring",
                                 "state": "open"}
            engine._apply({"seq": i + 1, "ts": T0, "kind": "naop_result", "payload": {
                "task_id": tid, "sha256": "0" * 64, "flags": [],
                "result": {"status": "failed"}, "provenance": None}})
        step = {"node": "muse-exp-01", "function": "scheduled-documentary-monitoring"}
        self.assertTrue(any("paused" in b for b in engine.blockers(step, "schedule", T0)))
        other = {"node": "muse-exp-01", "function": "documentary-research"}
        self.assertFalse(any("paused" in b for b in engine.blockers(other, "manual", T0)))


class ProvenancePreflight(NaopTest):
    """NAOP-PREFLIGHT-01 A0: merge window, result hash, fail-fast recording."""

    def sidecar_path(self, box=None, task_id=PROBE):
        return (box or self.box).root / RUN_DIR / "results" / f"{task_id}.provenance.json"

    def write_sidecar(self, obj, box=None, task_id=PROBE):
        self.sidecar_path(box, task_id).write_text(json.dumps(obj), encoding="utf-8")

    def valid_sidecar(self, box=None, task_id=PROBE, **changes):
        box = box or self.box
        raw = (box.root / RUN_DIR / "results" / f"{task_id}.json").read_bytes()
        return {"pr_number": 1, "merge_commit": "a" * 40, "merged_at": T0 + 60,
                "result_sha256": hashlib.sha256(raw).hexdigest(), **changes}

    def rejected_entries(self, box=None):
        engine = (box or self.box).engine()
        return [e for e in engine.ledger.entries() if e["kind"] == "naop_result_rejected"]

    def test_positive_control_accepted_exactly_once(self):
        self.begin()
        self.box.answer(PROBE)
        sidecar = json.loads(self.sidecar_path().read_text(encoding="utf-8"))
        raw = (self.box.root / RUN_DIR / "results" / f"{PROBE}.json").read_bytes()
        self.assertEqual(set(sidecar),
                         {"pr_number", "merge_commit", "merged_at", "result_sha256"})
        self.assertGreater(sidecar["pr_number"], 0)
        self.assertEqual(sidecar["result_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(self.box.engine().tick(T0 + 60)["accepted"], [PROBE])
        self.assertEqual(self.box.engine().tick(T0 + 120)["accepted"], [])
        results = [e for e in self.box.engine().ledger.entries()
                   if e["kind"] == "naop_result"]
        self.assertEqual(len(results), 1)

    def test_legacy_three_key_sidecar_is_unprovenanced_not_accepted(self):
        self.begin()
        self.box.answer(PROBE)
        legacy = self.valid_sidecar()
        del legacy["result_sha256"]
        self.write_sidecar(legacy)
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual((report["accepted"], report["unprovenanced"]), ([], [PROBE]))
        # Past expiry it still does not expire or strike: the stall is
        # surfaced in status() so a late-recorded in-time merge stays possible.
        report = self.box.engine().tick(T0 + 4 * DAY)
        self.assertEqual((report["accepted"], report["expired"]), ([], []))
        engine = self.box.engine()
        self.assertEqual(engine.tasks[PROBE]["state"], "open")
        self.assertEqual(engine.strikes, {})
        status = engine.status(T0 + 4 * DAY)
        self.assertEqual(status["unprovenanced"], [PROBE])
        self.assertEqual(status["provenance_overdue"], [PROBE])

    def test_merge_before_issue_rejected_without_strike_then_correctable(self):
        self.begin()
        self.box.answer(PROBE)
        self.write_sidecar(self.valid_sidecar(merged_at=T0 - 1))
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual(report["accepted"], [])
        self.assertIn("before the task was issued", report["rejected"][0]["issues"][0])
        self.box.engine().tick(T0 + 120)  # same bytes, same reason: deduplicated
        self.assertEqual(len(self.rejected_entries()), 1)
        engine = self.box.engine()
        self.assertEqual((engine.tasks[PROBE]["state"], engine.strikes), ("open", {}))
        engine.record_provenance(PROBE, 2, "b" * 40, T0 + 60, "synthetic", T0 + 120)
        self.assertEqual(self.box.engine().tick(T0 + 120)["accepted"], [PROBE])

    def test_merge_at_issue_and_within_skew_accepted_beyond_skew_rejected(self):
        self.begin()
        self.box.answer(PROBE)
        self.write_sidecar(self.valid_sidecar(
            merged_at=T0 + 60 + MERGED_AT_SKEW_SECONDS + 1))
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual(report["accepted"], [])
        self.assertIn("in the future", report["rejected"][0]["issues"][0])
        self.write_sidecar(self.valid_sidecar(
            merged_at=T0 + 60 + MERGED_AT_SKEW_SECONDS))
        self.assertEqual(self.box.engine().tick(T0 + 60)["accepted"], [PROBE])

    def test_result_sha256_mismatch_is_integrity_error_not_unprovenanced(self):
        self.begin()
        self.box.answer(PROBE)
        result_path = self.box.root / RUN_DIR / "results" / f"{PROBE}.json"
        original = result_path.read_bytes()
        obj = json.loads(original)
        obj["summary"] = "Tampered after the merge."
        result_path.write_text(json.dumps(obj), encoding="utf-8")
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual((report["accepted"], report["unprovenanced"]), ([], []))
        self.assertIn("integrity error", report["rejected"][0]["issues"][0])
        self.box.engine().tick(T0 + 120)
        self.assertEqual(len(self.rejected_entries()), 1)  # deduplicated
        engine = self.box.engine()
        self.assertEqual((engine.tasks[PROBE]["state"], engine.strikes), ("open", {}))
        result_path.write_bytes(original)  # restoring the merged bytes recovers
        self.assertEqual(self.box.engine().tick(T0 + 180)["accepted"], [PROBE])

    def test_no_unauthorized_acceptance_across_invalid_provenance(self):
        cases = {
            "legacy_three_keys": lambda s: {k: v for k, v in s.items()
                                            if k != "result_sha256"},
            "pr_number_zero": lambda s: {**s, "pr_number": 0},
            "merged_before_issue": lambda s: {**s, "merged_at": T0 - 1},
            "merged_in_future": lambda s: {**s, "merged_at": T0 + 60
                                           + MERGED_AT_SKEW_SECONDS + 1},
            "merged_beyond_expiry": lambda s: {**s, "merged_at": T0 + 3 * DAY},
            "sha_mismatch": lambda s: {**s, "result_sha256": "0" * 64},
            "sha_missing_value": lambda s: {**s, "result_sha256": None},
        }
        accepted = 0
        for name, mutate in cases.items():
            with self.subTest(case=name):
                folder = tempfile.TemporaryDirectory()
                self.addCleanup(folder.cleanup)
                box = Sandbox(ROOT, Path(folder.name))
                box.enable(["wake-gptdot"])
                box.engine().start("wake-gptdot", "synthetic", T0)
                box.engine().tick(T0)
                box.answer(PROBE)
                self.write_sidecar(mutate(self.valid_sidecar(box)), box)
                report = box.engine().tick(T0 + 60)
                accepted += len(report["accepted"]) + len(report["held"])
                self.assertEqual(report["accepted"], [])
        self.assertEqual(accepted, 0)

    def test_record_provenance_fail_fast_and_writes_nothing(self):
        self.begin()
        self.box.answer(PROBE)
        self.sidecar_path().unlink()
        engine = self.box.engine()
        bad_calls = [
            dict(pr_number=0), dict(pr_number=-1), dict(pr_number=True),
            dict(merge_commit="not-hex!"), dict(merged_at=T0 - 1),
            dict(merged_at=T0 + 60 + MERGED_AT_SKEW_SECONDS + 1),
            dict(result_sha256="xyz"), dict(result_sha256="0" * 64),
            dict(approver="someone-else"),
        ]
        for changes in bad_calls:
            with self.subTest(changes=changes):
                call = dict(task_id=PROBE, pr_number=1, merge_commit="a" * 40,
                            merged_at=T0 + 60, approver="synthetic", now=T0 + 60)
                call.update(changes)
                with self.assertRaises(ConfigError):
                    engine.record_provenance(**call)
                self.assertFalse(self.sidecar_path().exists())
        with self.assertRaises(ConfigError):
            engine.record_provenance("ghost.1.step", 1, "a" * 40, T0 + 60,
                                     "synthetic", T0 + 60)
        # A valid record binds the hash of the bytes on disk.
        engine.record_provenance(PROBE, 3, "c" * 40, T0 + 60, "synthetic", T0 + 60)
        sidecar = json.loads(self.sidecar_path().read_text(encoding="utf-8"))
        raw = (self.box.root / RUN_DIR / "results" / f"{PROBE}.json").read_bytes()
        self.assertEqual(sidecar["result_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(self.box.engine().tick(T0 + 60)["accepted"], [PROBE])
        # Once accepted, provenance cannot be rewritten through the sidecar.
        with self.assertRaises(ConfigError):
            self.box.engine().record_provenance(PROBE, 4, "d" * 40, T0 + 60,
                                                "synthetic", T0 + 120)

    def test_record_provenance_needs_result_bytes_or_supplied_hash(self):
        self.begin()
        engine = self.box.engine()
        with self.assertRaises(ConfigError):
            engine.record_provenance(PROBE, 1, "a" * 40, T0 + 60,
                                     "synthetic", T0 + 60)
        self.assertFalse(self.sidecar_path().exists())
        engine.record_provenance(PROBE, 1, "a" * 40, T0 + 60, "synthetic",
                                 T0 + 60, result_sha256="0" * 64)
        self.box.answer(PROBE)  # real bytes differ from the recorded hash
        # answer() rewrote the sidecar; restore the operator-recorded one.
        self.write_sidecar(self.valid_sidecar(result_sha256="0" * 64))
        report = self.box.engine().tick(T0 + 60)
        self.assertEqual(report["accepted"], [])
        self.assertIn("integrity error", report["rejected"][0]["issues"][0])

    def test_post_stop_result_refused_and_reactivation_issues_new_task(self):
        self.begin()
        self.box.engine().stop("synthetic", T0 + 60)
        self.box.answer(PROBE)  # merged files land after the stop
        report = self.box.engine().tick(T0 + 120)
        self.assertEqual(report["accepted"], [])
        self.assertEqual(self.box.engine().tasks[PROBE]["state"], "withdrawn")
        with self.assertRaises(ConfigError):  # withdrawn: no provenance either
            self.box.engine().record_provenance(PROBE, 1, "a" * 40, T0 + 60,
                                                "synthetic", T0 + 120)
        # Reactivation is a new run and a new task; the old result is not
        # recycled into it.
        self.box.engine().start("wake-gptdot", "synthetic", T0 + 180)
        report = self.box.engine().tick(T0 + 180)
        self.assertEqual(report["issued"], ["wake-gptdot.2.probe"])
        self.box.answer("wake-gptdot.2.probe")
        report = self.box.engine().tick(T0 + 240)
        self.assertEqual(report["accepted"], ["wake-gptdot.2.probe"])
        self.assertEqual(self.box.engine().tasks[PROBE]["state"], "withdrawn")

    def test_cli_merged_at_requires_timezone(self):
        self.assertEqual(naop.parse_merged_at("1970-01-01T00:01:00Z"), 60)
        self.assertEqual(naop.parse_merged_at("1970-01-01T01:01:00+01:00"), 60)
        for value in ("2026-12-24T10:00:00", "2026-12-24", "not-a-date", ""):
            with self.subTest(value=value):
                with self.assertRaises(ConfigError):
                    naop.parse_merged_at(value)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(naop.main(
                ["--root", str(self.box.root), "provenance", PROBE, "--pr", "1",
                 "--commit", "a" * 40, "--merged-at", "2026-12-24T10:00:00",
                 "--approver", "synthetic"]), 2)


class RollbackStep1(NaopTest):
    def ledger_path(self):
        return self.box.root / RUN_DIR / "ledger.jsonl"

    def test_checkpoint_detects_rollback_to_valid_prefix(self):
        self.begin()
        lines = self.ledger_path().read_bytes().splitlines(keepends=True)
        self.assertGreater(len(lines), 1)
        self.ledger_path().write_bytes(b"".join(lines[:-1]))
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_empty_and_truncated_ledger_fail_closed(self):
        self.begin()
        raw = self.ledger_path().read_bytes()
        self.ledger_path().write_bytes(b"")
        with self.assertRaises(ConfigError):
            self.box.engine()
        self.ledger_path().write_bytes(raw + b"{")
        with self.assertRaises(ConfigError):
            self.box.engine()

    def test_complete_tail_without_newline_appends_cleanly(self):
        self.begin()
        self.ledger_path().write_bytes(self.ledger_path().read_bytes().rstrip(b"\n"))
        self.box.engine().stop("synthetic", T0 + 60)
        self.assertTrue(RunLedger(self.ledger_path()).verify_chain())

    def test_stale_engine_reloads_state_and_switch(self):
        self.box.enable(["wake-gptdot"])
        stale = self.box.engine()
        self.box.engine().start("wake-gptdot", "synthetic", T0)
        with self.assertRaises(ConfigError):
            stale.start("wake-gptdot", "synthetic", T0)
        self.box.edit(ACTIVATION / "switch.json", enabled=False)
        self.assertFalse(stale.tick(T0 + 60)["enabled"])

    def test_backward_clock_stop_fail_closed_and_close_empties_inbox(self):
        self.begin()
        with self.assertRaises(ConfigError):
            self.box.engine().stop("synthetic", T0 - 1)
        self.box.engine().close("wake-gptdot.1", "synthetic", T0 + 60)
        inbox = (self.box.root / RUN_DIR / "inbox" / "gptdot-exp-01.md").read_text()
        self.assertIn("Nessun compito aperto", inbox)

    def test_missing_checkpoint_fail_closed_and_migration(self):
        self.begin()
        (self.box.root / RUN_DIR / "checkpoint.json").unlink()
        with self.assertRaises(ConfigError):
            self.box.engine()
        with self.assertRaises(ConfigError):
            Engine.migrate_checkpoint(self.box.root, "someone-else")
        out = Engine.migrate_checkpoint(self.box.root, "synthetic")
        self.assertTrue(out["checkpoint_migrated"])
        self.box.engine()

    def test_checkpoint_write_failure_distinct_and_realigns(self):
        self.begin()
        original = RunLedger.write_checkpoint
        RunLedger.write_checkpoint = lambda self: (_ for _ in ()).throw(OSError("boom"))
        try:
            with self.assertRaisesRegex(ConfigError, "entry recorded"):
                self.box.engine().stop("synthetic", T0 + 60)
        finally:
            RunLedger.write_checkpoint = original
        checkpoint = json.loads((self.box.root / RUN_DIR / "checkpoint.json").read_text())
        self.assertLess(checkpoint["seq"], len(self.ledger_path().read_bytes().splitlines()) - 1)
        self.box.engine().tick(T0 + 120)
        checkpoint = json.loads((self.box.root / RUN_DIR / "checkpoint.json").read_text())
        self.assertEqual(checkpoint["seq"], len(self.ledger_path().read_bytes().splitlines()) - 1)

    def test_expired_decisions_degraded_status_stop_only(self):
        self.begin()
        path=self.box.root/ACTIVATION/"decisions.json"; data=json.loads(path.read_text())
        for e in data["decisions"]: e["approved_on"]="2020-01-01"; e["expires_on"]="2020-01-31"
        path.write_text(json.dumps(data))
        engine=Engine(self.box.root,allow_expired=True)
        self.assertTrue(engine.status(T0)["expired"])
        self.assertEqual(engine.stop("synthetic",T0+60)["closed_runs"],["wake-gptdot.1"])
        with self.assertRaises(ConfigError): engine.tick(T0+120)
        with self.assertRaises(ConfigError): engine.start("wake-gptdot","synthetic",T0+120)

    def test_audit2_orphan_migration_once_intent_and_stop_idempotent(self):
        self.begin()
        with self.assertRaises(ConfigError):
            Engine.migrate_checkpoint(self.box.root, "synthetic")
        self.box.engine().stop("synthetic", T0 + 60)
        before=len(self.ledger_path().read_bytes().splitlines())
        out=self.box.engine().stop("synthetic", T0 + 120)
        self.assertTrue(out["idempotent"])
        self.assertEqual(before,len(self.ledger_path().read_bytes().splitlines()))
        self.ledger_path().unlink()
        with self.assertRaisesRegex(ConfigError,"orphan"):
            self.box.engine()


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
