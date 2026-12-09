"""M13 G-parity gate: verify 100% offline parity against frozen GD2 runs (26/26, 38/38, 114/114).

Reads only frozen artifacts under `eval/results/` and `data/llm_cache/gemini.jsonl`; writes
nothing to `eval/results/` or databases and makes 0 live API calls (`DEMO_OFFLINE=1`).

    py scripts/m13_verify_gd2_parity.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from eval.harness import rca
from eval.harness.runner import RESULTS
from packages.graph.service_graph import load_graph
from services.rca_agent import pipeline

CASES: tuple[tuple[str, str, int], ...] = (
    ("eval/configs/rca_final.yaml", "rca_final_val_v1", 26),
    ("eval/configs/rca_final_test.yaml", "rca_final_test_v1", 38),
    ("eval/configs/rca_sens_test.yaml", "rca_sens_test_c3rolling_v1", 114),
)


def verify_all() -> None:
    os.environ["DEMO_OFFLINE"] = "1"
    os.environ.pop("GEMINI_API_KEY", None)
    os.environ.pop("GOOGLE_API_KEY", None)

    graph = load_graph()
    cache_path = REPO / "data" / "llm_cache" / "gemini.jsonl"

    for config_rel, expected_ref, expected_count in CASES:
        cfg_path = REPO / config_rel
        config = rca.load_rca_config(cfg_path)
        fp = rca.config_fingerprint(config)
        if fp != pipeline.EXPECTED_METHOD_FINGERPRINT:
            raise AssertionError(
                f"{config_rel}: fingerprint {fp} != {pipeline.EXPECTED_METHOD_FINGERPRINT}"
            )
        ref_run = str(config["run_id"])
        if ref_run != expected_ref:
            raise AssertionError(f"{config_rel}: run_id {ref_run} != {expected_ref}")

        inp = config["input"]
        evidence_run = str(inp["evidence_run"])
        if "alerts_run" in inp:
            loaded = pipeline.load_alerts(
                alerts_run=str(inp["alerts_run"]),
                evidence_run=evidence_run,
                run_id=f"g_parity_{ref_run}",
                results_root=RESULTS,
            )
        else:
            loaded, _, _ = pipeline.load_alerts_from_ctav_variant(
                source_cfg=inp,
                expected_split=str(config["split"]),
                evidence_run=evidence_run,
                run_id=f"g_parity_{ref_run}",
                results_root=RESULTS,
            )

        _, located, _, _ = pipeline._evaluate_stages(
            config, loaded.inputs, graph, f"g_parity_{ref_run}"
        )
        sum_stats, summaries = pipeline._summarize_from_cache(
            config=config,
            located=located,
            inputs=loaded.inputs,
            evidence_by_window=loaded.evidence_by_window,
            graph=graph,
            run_id=f"g_parity_{ref_run}",
            reference_run_id=ref_run,
            cache_path=cache_path,
        )
        parity = pipeline.check_parity(located, summaries, RESULTS / ref_run)
        matched = (
            parity["incidents_matched"],
            parity["rankings_matched"],
            parity["reports_matched"],
        )
        if matched != (expected_count, expected_count, expected_count):
            raise AssertionError(f"{config_rel}: parity mismatch {parity}")
        if sum_stats["cache_hits"] != sum_stats["llm_calls"]:
            raise AssertionError(f"{config_rel}: cache miss detected {sum_stats}")
        print(
            f"[PASS] {ref_run:28s} parity={expected_count}/{expected_count} "
            f"rankings={expected_count}/{expected_count} reports={expected_count}/{expected_count} "
            f"fp={fp} cache_hit={sum_stats['cache_hits']}/{sum_stats['llm_calls']} api_calls=0"
        )


if __name__ == "__main__":
    verify_all()
