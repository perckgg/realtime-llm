"""Unit tests for M13 (G-parity) tech-debt fixes and `packages.core` v1.0.0 surface."""

from __future__ import annotations

import gzip
import io
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Self

import numpy as np
import pandas as pd
import psycopg
import pytest
from fastapi import HTTPException

from eval.harness import ctav, h1, rescue
from packages.schemas.models import AlertCandidate, ContextEvent, JudgedAlert, RetrievalResult
from services.api import main as api_main
from services.api import readers
from services.judge import backends
from services.judge.backends import JUDGE_MODEL, PAPER_MODEL, GeminiBackend
from services.judge.cache import ResponseCache
from services.judge.llm_judge import LLMJudge
from services.judge.policy import PolicyConfig
from services.judge.registry import build_judge
from services.judge.routing import RoutingConfig

T0 = datetime(2023, 1, 1, 12, 0, tzinfo=UTC)


# --- 1. Rescue infeasible-point bug (eval/harness/rescue.py:186-211) -------------------------


def _make_rescue_fixture(tmp_path: Path, *, judge_w2: bool) -> tuple[dict[str, Any], rescue.Base, pd.DataFrame, Path]:
    """Two non-candidate windows (w1, w2): p_low rescues {w1, w2} (infeasible when cap=1),
    p_high rescues {w1} (feasible)."""
    ids = ["w0", "w1", "w2"]
    label = np.array([True, True, False], dtype=bool)
    telemetry = np.array([True, True, True], dtype=bool)
    predicted_base = np.array([True, False, False], dtype=bool)

    class _DummyReplay:
        pass

    replay = _DummyReplay()
    replay.ids = ids  # type: ignore[attr-defined]
    replay.label = label  # type: ignore[attr-defined]
    replay.telemetry = telemetry  # type: ignore[attr-defined]

    outcome = ctav.Outcome(
        predicted=predicted_base,
        decisions=["alert", "non_alert", "non_alert"],
        alerts={},
        escalations={},
        llm_calls=2,
        tier2_calls=2,
        prompt_tokens=100,
        completion_tokens=20,
        counts=Counter(),
    )
    variant = ctav.Variant(
        name="ctav",
        mode="topology_only",
        policy=PolicyConfig(
            theta_local=0.80,
            theta_topo=0.85,
            gating=False,
            anchoring=False,
            require_evidence=True,
        ),
        routing=RoutingConfig(enabled=False),
        baseline="dev",
        percentile=90,
    )
    base = rescue.Base(replay=replay, variant=variant, outcome=outcome, mask=telemetry)  # type: ignore[arg-type]

    frame = pd.DataFrame(
        {
            "window_id": ids,
            "is_candidate": [1, 0, 0],
            "lambda_log": [0.0, 0.0, 0.0],
            "phi_topo": [0.0, 0.9, 0.5],
            "delta_time": [0.0, 0.9, 0.5],
        }
    )

    results = tmp_path / "results"
    judged_dir = results / "rescue_judged_run"
    judged_dir.mkdir(parents=True)
    judged_windows = ["w1", "w2"] if judge_w2 else ["w1"]
    with (judged_dir / "judged.jsonl").open("w", encoding="utf-8") as handle:
        for wid in judged_windows:
            alert = JudgedAlert(
                alert_id=f"cand-{wid}:hybrid_bm25_graph:r0",
                candidate_id=f"cand-{wid}",
                window_id=wid,
                service="frontend",
                ts=T0,
                verdict="TRUE_ALERT",
                raw_verdict="TRUE_ALERT",
                confidence=0.95,
                reasoning="test",
                evidence_event_ids=["e1"],
                evidence_origin="local",
                routing_tier=2,
                judge_backend="gemini-2.5-flash",
                llm_latency_ms=10.0,
                cache_hit=True,
            )
            handle.write(alert.model_dump_json() + "\n")
    (judged_dir / "per_window.csv").write_text(
        "window_id,service,start_ts,label_is_fault,label_fault_type,label_root_cause,"
        "has_telemetry,anomaly_score,is_candidate,verdict,prompt_tokens,completion_tokens\n"
        "w0,frontend,2023-01-01T12:00:00+00:00,1,cpu_contention,frontend,1,0.9,1,TRUE_ALERT,50,10\n"
        "w1,frontend,2023-01-01T12:01:00+00:00,1,cpu_contention,frontend,1,0.4,0,TRUE_ALERT,50,10\n"
        "w2,frontend,2023-01-01T12:02:00+00:00,0,normal,,1,0.4,0,FALSE_POSITIVE,50,10\n",
        encoding="utf-8",
    )
    (judged_dir / "retrieval.jsonl").write_text("", encoding="utf-8")

    anchor_dir = results / "anchor_run"
    anchor_dir.mkdir(parents=True)
    with gzip.open(anchor_dir / "events.jsonl.gz", "wt", encoding="utf-8") as gz:
        for wid in judged_windows:
            gz.write(
                json.dumps(
                    {
                        "run": "rescue_judged_run",
                        "window_id": wid,
                        "event_id": "e1",
                        "service": "frontend",
                        "origin": "local",
                        "modality": "trace",
                        "severity": "INFO",
                        "duration_ms": 500.0,
                        "dev": {"90": 100.0},
                    }
                )
                + "\n"
            )

    config = {
        "kind": "rescue",
        "run_id": "test_rescue",
        "split": "val",
        "features": "feat",
        "ctav": "ctav.yaml",
        "judged_run": "rescue_judged_run",
        "anchor_features": "anchor_run",
        "max_call_increase": 0.5,  # cap = 0.5 * 2 = 1 added call -> tau=0.8 feasible (1), tau=0.4 infeasible (2)
        "grid": {
            "points": [
                {"eta": [0.0, 0.5, 0.5], "tau": 0.8},
                {"eta": [0.0, 0.5, 0.5], "tau": 0.4},
            ]
        },
        "n_boot": 50,
        "seed": 42,
    }
    return config, base, frame, results


def test_rescue_evaluate_skips_unjudged_infeasible_points(tmp_path: Path) -> None:
    config, base, frame, results = _make_rescue_fixture(tmp_path, judge_w2=False)
    report = rescue.evaluate(config, base, frame, results)
    assert len(report["points"]) == 1
    assert report["points"][0]["name"] == "eta=(0,0.5,0.5)|tau=0.8"
    assert len(report["infeasible_points"]) == 1
    assert report["infeasible_points"][0]["name"] == "eta=(0,0.5,0.5)|tau=0.4"
    assert report["infeasible_points"][0]["feasible"] is False
    assert report["infeasible_points"][0]["skipped_unjudged"] is True
    assert report["selected"]["name"] == "eta=(0,0.5,0.5)|tau=0.8"

    # Writing points.csv succeeds even when infeasible points were skipped.
    out_dir = tmp_path / "out"
    rescue.write(report, out_dir, "kind: rescue\n")
    assert (out_dir / "rescue.json").exists()
    assert (out_dir / "points.csv").exists()


def test_rescue_evaluate_still_raises_for_unjudged_feasible_point(tmp_path: Path) -> None:
    config, base, frame, results = _make_rescue_fixture(tmp_path, judge_w2=False)
    config["max_call_increase"] = 1.5  # cap = 3 -> tau=0.4 becomes feasible, w2 is unjudged
    with pytest.raises(ValueError, match="rescued windows were never judged"):
        rescue.evaluate(config, base, frame, results)


# --- 2. Judge registry tightening & malformed JSON handling ----------------------------------


def test_registry_enforces_registered_model_and_paper_replay(tmp_path: Path) -> None:
    cache = str(tmp_path / "c.jsonl")
    # Default JUDGE_MODEL succeeds.
    judge = build_judge({"backend": "api", "cache_path": cache, "timeout_seconds": 15.0})
    assert isinstance(judge.backend, GeminiBackend)
    assert judge.backend.model == JUDGE_MODEL
    assert judge.backend.timeout_seconds == pytest.approx(15.0)

    # Unregistered Gemini models (including flash-lite without cache_read_paths, and 3.x) are rejected.
    with pytest.raises(ValueError, match="unregistered API model"):
        build_judge({"backend": "api", "model": PAPER_MODEL, "cache_path": cache})
    with pytest.raises(ValueError, match="unregistered API model"):
        build_judge({"backend": "api", "model": "gemini-3.8-flash", "cache_path": cache})

    # PAPER_MODEL is permitted when cache_read_paths is set (G-paper replay).
    replay_judge = build_judge(
        {
            "backend": "api",
            "model": PAPER_MODEL,
            "cache_path": cache,
            "cache_read_paths": [str(tmp_path / "paper.jsonl")],
        }
    )
    assert isinstance(replay_judge.backend, GeminiBackend)
    assert replay_judge.backend.model == PAPER_MODEL

    # Explicit opt-in flag allows future GĐ3 / Production BYOK models.
    custom_judge = build_judge(
        {
            "backend": "api",
            "model": "gemini-3.8-flash",
            "cache_path": cache,
            "allow_unregistered_model": True,
        }
    )
    assert isinstance(custom_judge.backend, GeminiBackend)
    assert custom_judge.backend.model == "gemini-3.8-flash"


@pytest.mark.parametrize("raw_body", [b"", b"not-json", b"[]"])
def test_malformed_http_200_json_is_retried_and_returns_manual_review(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, raw_body: bytes
) -> None:
    calls = 0

    class _FakeResponse(io.BytesIO):
        def __enter__(self) -> Self:
            return self

        def __exit__(self, *args: object) -> None:
            self.close()

    def fake_urlopen(req: object, timeout: float) -> _FakeResponse:
        nonlocal calls
        calls += 1
        return _FakeResponse(raw_body)

    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(backends.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(backends.time, "sleep", lambda seconds: None)

    backend = GeminiBackend(ResponseCache(tmp_path / "c.jsonl"), model=JUDGE_MODEL, max_retries=1)
    cand = AlertCandidate(
        candidate_id="c1",
        window_id="w1",
        service="frontend",
        pod="frontend-0",
        ts=T0,
        end_ts=T0,
        anomaly_score=0.95,
        source="metric",
    )
    ctx = RetrievalResult(
        strategy="bm25_hybrid",
        events=[
            ContextEvent(
                event_id="e1",
                modality="log",
                ts=T0,
                service="frontend",
                content="err",
                score=0.8,
                origin="local",
                debug={"source": "nezha_log", "severity": "ERROR"},
            )
        ],
        latency_ms=1.0,
        token_estimate=5,
    )
    judged = LLMJudge(backend).evaluate(cand, ctx)
    assert calls == 2
    assert judged.verdict == "UNCERTAIN"
    assert judged.debug["status"] == "manual_review"
    assert judged.debug["error"]


# --- 3. API config-driven defaults, path traversal guard, readiness & DB-down 503 ------------


def test_api_readers_config_defaults_and_safety(tmp_path: Path) -> None:
    threshold, weights = readers.load_c1_defaults()
    assert threshold == pytest.approx(0.85)
    assert (weights.alpha, weights.beta, weights.gamma) == pytest.approx((0.35, 0.25, 0.40))
    assert weights.tau_seconds == pytest.approx(300.0)
    assert weights.graph_max_distance == 2

    # Custom config overrides defaults without code changes.
    cfg = tmp_path / "custom_c1.yaml"
    cfg.write_text(
        "detector:\n  threshold: 0.91\nretrieval:\n  params:\n"
        "    alpha: 0.5\n    beta: 0.2\n    gamma: 0.3\n    tau_seconds: 120\n    graph_max_distance: 3\n",
        encoding="utf-8",
    )
    t2, w2 = readers.load_c1_defaults(cfg)
    assert t2 == pytest.approx(0.91)
    assert (w2.alpha, w2.beta, w2.gamma, w2.tau_seconds, w2.graph_max_distance) == (0.5, 0.2, 0.3, 120.0, 3)

    # Path traversal is rejected.
    assert readers._safe_run_dir("../configs") is None
    assert readers._safe_run_dir("a/b") is None
    assert readers._safe_run_dir("..") is None
    assert readers.get_run_metrics("../configs") is None

    # Wrong column count raises ValueError instead of silent drift.
    with pytest.raises(ValueError, match="expected 30 columns"):
        readers._row_to_alert(("only", "two"))


def test_api_readiness_and_db_unavailable_503(monkeypatch: pytest.MonkeyPatch) -> None:
    assert api_main.health().status == "ok"

    monkeypatch.setattr(readers, "check_db_health", lambda: {"clickhouse": True, "postgres": True})
    ok = api_main.readiness()
    assert ok.model_dump() == {"status": "ok", "clickhouse": True, "postgres": True}

    monkeypatch.setattr(readers, "check_db_health", lambda: {"clickhouse": True, "postgres": False})
    with pytest.raises(HTTPException) as exc_info:
        api_main.readiness()
    assert exc_info.value.status_code == 503
    assert isinstance(exc_info.value.detail, dict)
    assert exc_info.value.detail["status"] == "degraded"

    assert psycopg.OperationalError in api_main.app.exception_handlers
    resp = api_main._db_unavailable_handler(None, psycopg.OperationalError("connection refused"))  # type: ignore[arg-type]
    assert resp.status_code == 503
    assert "Database unavailable" in json.loads(bytes(resp.body).decode("utf-8"))["detail"]


# --- 4. H1 configurable gate_thetas, eval CLI `ablation`, and `packages.core` v1.0.0 --------


def test_h1_analyze_accepts_custom_gate_thetas() -> None:
    rows = [
        {"candidate_id": "c1", "is_fault": False, "raw_verdict": "TRUE_ALERT", "verdict": "TRUE_ALERT", "confidence": 0.88}
    ]
    report = h1.analyze({"ref": rows}, seed=42, gate_thetas=(0.75, 0.90))
    gate = report["conditions"]["ref"]["normal"]["gate"]
    assert set(gate) == {"0.75", "0.90"}
    assert gate["0.75"] == pytest.approx(1.0)
    assert gate["0.90"] == pytest.approx(0.0)


def test_eval_cli_ablation_dispatches_by_kind(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import eval.__main__ as eval_cli

    called: list[str] = []
    monkeypatch.setattr(eval_cli, "_ctav", lambda args: (called.append("ctav"), 0)[1])
    monkeypatch.setattr(eval_cli, "_rescue", lambda args: (called.append("rescue"), 0)[1])

    ctav_cfg = tmp_path / "ctav.yaml"
    ctav_cfg.write_text("kind: ctav\n", encoding="utf-8")
    rescue_cfg = tmp_path / "rescue.yaml"
    rescue_cfg.write_text("kind: rescue\n", encoding="utf-8")

    monkeypatch.setattr("sys.argv", ["eval", "ablation", "--config", str(ctav_cfg)])
    assert eval_cli.main() == 0
    monkeypatch.setattr("sys.argv", ["eval", "ablation", "--config", str(rescue_cfg)])
    assert eval_cli.main() == 0
    assert called == ["ctav", "rescue"]


def test_packages_core_facade_v1() -> None:
    from packages import core

    assert core.__version__ == "1.0.0"
    for symbol in (
        "SourceAdapter",
        "Detector",
        "RetrievalStrategy",
        "Judge",
        "PolicyConfig",
        "apply_policy",
        "HybridBm25GraphRetriever",
        "Bm25HybridRetriever",
        "LLMJudge",
        "group_alerts",
        "propagation_path",
        "Summarizer",
    ):
        assert hasattr(core, symbol)
