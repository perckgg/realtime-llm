"""Versioned public core facade (`core-v1.0.0`, M13 / QD-052).

Exposes the reusable algorithm core shared by both:
1. Phase 3 (GD3) research pipeline extensions (`C3-Online`, streaming, multi-hop RCA), and
2. The separate product repository (`alert-triage`) importing `core-v1.0.0` without pulling
   in `eval/`, ClickHouse, PostgreSQL, or FastAPI runtime code.
"""

from __future__ import annotations

from packages.graph.service_graph import ServiceGraph, load_graph
from packages.schemas.models import (
    AlertCandidate,
    ContextEvent,
    DiagnosticReport,
    Incident,
    JudgedAlert,
    RetrievalBudget,
    RetrievalResult,
    TelemetryWindow,
)
from packages.schemas.protocols import Detector, Judge, RetrievalStrategy, SourceAdapter
from services.detector.isolation_forest import IsolationForestDetector
from services.judge.backends import JUDGE_MODEL, GeminiBackend, JudgeBackend, MockBackend
from services.judge.cache import ResponseCache
from services.judge.llm_judge import LLMJudge
from services.judge.policy import EvidenceFact, PolicyConfig, apply_policy
from services.judge.registry import REGISTERED_API_MODELS, build_judge
from services.judge.routing import RoutingConfig, route
from services.rca_agent.grouping import group_alerts
from services.rca_agent.propagation import Sign, propagation_path
from services.rca_agent.summarizer import Summarizer, SummaryResult
from services.retrieval.bm25_hybrid import Bm25HybridRetriever
from services.retrieval.hybrid_bm25_graph import HybridBm25GraphRetriever

__version__ = "1.0.0"

__all__ = [
    "JUDGE_MODEL",
    "REGISTERED_API_MODELS",
    "AlertCandidate",
    "Bm25HybridRetriever",
    "ContextEvent",
    "Detector",
    "DiagnosticReport",
    "EvidenceFact",
    "GeminiBackend",
    "HybridBm25GraphRetriever",
    "Incident",
    "IsolationForestDetector",
    "Judge",
    "JudgeBackend",
    "JudgedAlert",
    "LLMJudge",
    "MockBackend",
    "PolicyConfig",
    "ResponseCache",
    "RetrievalBudget",
    "RetrievalResult",
    "RetrievalStrategy",
    "RoutingConfig",
    "ServiceGraph",
    "Sign",
    "SourceAdapter",
    "Summarizer",
    "SummaryResult",
    "TelemetryWindow",
    "__version__",
    "apply_policy",
    "build_judge",
    "group_alerts",
    "load_graph",
    "propagation_path",
    "route",
]
