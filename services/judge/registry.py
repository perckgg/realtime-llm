"""Builds the Judge from a run config's `judge:` block (eval/configs/*.yaml).

    judge:
      backend: api | mock      # QD-013: one fixed API model; mock only for G-port
      model: gemini-2.5-flash  # QD-021; gemini-2.5-flash-lite only for G-paper
      max_output_tokens: 1024
      require_evidence: true
      confidence_threshold: 0.80
      repeat: 0
      drop_metrics: []         # QD-023 (V20): metrics left out of the prompt; [] = GD1 prompt
      max_calls_per_minute: 200   # shared by all workers (QD-019)
      workers: 8                  # parallel judge threads in the harness (QD-019)
      cache_path: data/llm_cache/gemini.jsonl
      cache_read_paths: []     # extra read-only caches, e.g. GD1's (G-paper)
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path
from typing import Any

from services.judge.backends import (
    JUDGE_MODEL,
    PAPER_MODEL,
    GeminiBackend,
    JudgeBackend,
    MockBackend,
)
from services.judge.cache import ResponseCache
from services.judge.llm_judge import LLMJudge

DEFAULT_CACHE = Path("data/llm_cache/gemini.jsonl")
REGISTERED_API_MODELS: frozenset[str] = frozenset({JUDGE_MODEL})


def build_judge(config: Mapping[str, Any]) -> LLMJudge:
    backend_name = str(config.get("backend", "api"))
    backend: JudgeBackend
    if backend_name == "mock":
        backend = MockBackend()
    elif backend_name == "api":
        model = str(config.get("model", JUDGE_MODEL))
        cache_read_paths = [Path(p) for p in config.get("cache_read_paths") or []]
        allow_unregistered = bool(config.get("allow_unregistered_model", False))
        is_paper_replay = model == PAPER_MODEL and bool(cache_read_paths)
        if not allow_unregistered and model not in REGISTERED_API_MODELS and not is_paper_replay:
            raise ValueError(
                f"unregistered API model {model!r}: expected {JUDGE_MODEL!r} (QD-021; "
                f"{PAPER_MODEL!r} is only allowed with cache_read_paths for G-paper replay)"
            )
        if float(config.get("temperature", 0)) != 0:
            raise ValueError("temperature must be 0 (QD-013); it is part of the cache key")
        cache = ResponseCache(
            Path(config.get("cache_path") or DEFAULT_CACHE),
            cache_read_paths,
        )
        backend = GeminiBackend(
            cache,
            model=model,
            max_output_tokens=int(config.get("max_output_tokens", 1024)),
            timeout_seconds=float(config.get("timeout_seconds", 60.0)),
            max_retries=int(config.get("max_retries", 5)),
            max_calls_per_minute=int(config.get("max_calls_per_minute", 200)),
        )
    else:
        raise ValueError(f"unknown judge backend {backend_name!r} (api | mock)")
    threshold = config.get("confidence_threshold", 0.80)
    return LLMJudge(
        backend,
        require_evidence=bool(config.get("require_evidence", True)),
        confidence_threshold=None if threshold is None else float(threshold),
        repeat=int(config.get("repeat", 0)),
        drop_metrics=[str(name) for name in config.get("drop_metrics") or []],
    )
