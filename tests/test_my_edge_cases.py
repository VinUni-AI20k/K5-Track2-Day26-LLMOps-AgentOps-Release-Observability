"""Additional edge-case tests for digest, gate, release, and drift."""

import pytest

from lab.bundle import compute_digest
from lab.drift import psi
from lab.gate import QUALITY_CHECKS, decide
from lab.release import AUDIT_FIELDS, decide_and_record


def test_digest_order_independent_nested():
    b1 = {
        "name": "a",
        "model": "logix-mini",
        "params": {"temperature": 0.2, "max_tokens": 256},
        "prompt": "hello",
        "tools": [{"name": "lookup_order", "parameters": {"order_id": "string"}}],
        "commit_message": "msg 1",
    }
    b2 = {
        "commit_message": "msg 2",
        "tools": [{"parameters": {"order_id": "string"}, "name": "lookup_order"}],
        "prompt": "hello",
        "params": {"max_tokens": 256, "temperature": 0.2},
        "model": "logix-mini",
        "description": "extra",
    }
    assert compute_digest(b1) == compute_digest(b2)


def test_digest_ignores_missing_pinned_fields():
    b1 = {"model": "logix-mini", "prompt": "p"}
    b2 = {"model": "logix-mini", "prompt": "p", "params": {}}
    assert compute_digest(b1) != compute_digest(b2)


def test_gate_inconclusive_on_missing_or_low_coverage(policy, metrics):
    assert decide(metrics(), metrics(judge_coverage=0.89), policy)["decision"] == "INCONCLUSIVE"
    assert decide(metrics(n=10), metrics(), policy)["decision"] == "INCONCLUSIVE"
    assert decide(metrics(score=None), metrics(), policy)["decision"] == "INCONCLUSIVE"
    assert decide(metrics(p95_latency_ms=0.0), metrics(), policy)["decision"] == "INCONCLUSIVE"
    # INCONCLUSIVE takes precedence over FAIL
    g = decide(metrics(), metrics(n=5, tool_error_rate=0.9), policy)
    assert g["decision"] == "INCONCLUSIVE"


def test_gate_all_five_checks_computed_on_fail(policy, metrics):
    g = decide(
        metrics(score=0.9, p95_latency_ms=500.0, cost_per_item_usd=0.0001),
        metrics(json_valid_rate=0.90, tool_error_rate=0.10, score=0.85, p95_latency_ms=700.0, cost_per_item_usd=0.0003),
        policy,
    )
    assert g["decision"] == "FAIL"
    assert [c["name"] for c in g["checks"]] == list(QUALITY_CHECKS)
    assert all(not c["ok"] for c in g["checks"])
    assert len(g["reasons"]) == 5


def test_gate_exact_thresholds_pass(policy, metrics):
    g = decide(
        metrics(score=0.85, p95_latency_ms=1000.0, cost_per_item_usd=0.0001),
        metrics(json_valid_rate=0.95, tool_error_rate=0.05, score=0.83, p95_latency_ms=1300.0, cost_per_item_usd=0.0002),
        policy,
    )
    assert g["decision"] == "PASS"
    assert g["reasons"] == []


def test_release_paused_and_override(tmp_path, policy):
    from test_public import FakeBundle, FakeRegistry

    reg = FakeRegistry()
    audit = tmp_path / "audit.jsonl"

    rec_paused = decide_and_record(
        release_id="rel-1",
        gate_result={"decision": "INCONCLUSIVE"},
        candidate=FakeBundle(),
        baseline_entry=reg.by_label(),
        registry=reg,
        audit_path=audit,
        policy=policy,
        dataset_version="ds-1",
        evidence={"gate": "g.json"},
        actor="tester",
    )
    assert rec_paused["action"] == "paused"
    assert rec_paused["production_version_after"] == 1
    assert reg.labels["production"] == 1
    assert set(AUDIT_FIELDS).issubset(rec_paused.keys())

    # Invalid override name must not write audit or promote
    with pytest.raises(ValueError):
        decide_and_record(
            release_id="rel-2",
            gate_result={"decision": "FAIL"},
            candidate=FakeBundle(),
            baseline_entry=reg.by_label(),
            registry=reg,
            audit_path=audit,
            policy=policy,
            dataset_version="ds-1",
            evidence={},
            actor="tester",
            override={"name": "unknown-override", "reason": "urgent", "ticket": "INC-1"},
        )
    assert len(audit.read_text(encoding="utf-8").splitlines()) == 1

    # Valid override promotes
    rec_ovr = decide_and_record(
        release_id="rel-3",
        gate_result={"decision": "FAIL"},
        candidate=FakeBundle(),
        baseline_entry=reg.by_label(),
        registry=reg,
        audit_path=audit,
        policy=policy,
        dataset_version="ds-1",
        evidence={},
        actor="tester",
        override={"name": "emergency-promotion-v1", "reason": "sales urgent", "ticket": "INC-123"},
    )
    assert rec_ovr["action"] == "override-promoted"
    assert rec_ovr["production_version_after"] == 2
    assert reg.labels["production"] == 2


def test_psi_properties():
    e = {"a": 0.5, "b": 0.5}
    assert psi(e, e) == 0.0
    assert psi({"a": 0.8, "b": 0.2}, {"a": 0.2, "b": 0.8}) > 0.2
    assert psi({"a": 1.0}, {"b": 1.0}) > 0.0
