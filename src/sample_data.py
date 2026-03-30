from __future__ import annotations

from pathlib import Path

import pandas as pd


RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
MARKET_SIGNALS_PATH = RAW_DIR / "market_signals.csv"
COMPETITORS_PATH = RAW_DIR / "competitors.csv"


MARKET_SIGNALS = [
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "signal_type": "demand",
        "signal_label": "Rising agent automation demand",
        "intensity_score": 9,
        "impact_score": 9,
        "evidence": "Teams are shifting manual workflows to agent-assisted operations and AI copilots.",
    },
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "signal_type": "adoption",
        "signal_label": "Fast experimentation cycles",
        "intensity_score": 8,
        "impact_score": 8,
        "evidence": "Product teams want low-friction pilots before formal enterprise rollout.",
    },
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "signal_type": "risk",
        "signal_label": "Governance pressure",
        "intensity_score": 7,
        "impact_score": 8,
        "evidence": "Leaders demand observability, approvals, and traceability for AI-assisted decisions.",
    },
    {
        "sector": "Fintech Infrastructure",
        "segment": "Enterprise",
        "signal_type": "demand",
        "signal_label": "Modernization of payment stacks",
        "intensity_score": 8,
        "impact_score": 9,
        "evidence": "Large companies are replacing fragmented settlement and reconciliation workflows.",
    },
    {
        "sector": "Fintech Infrastructure",
        "segment": "Enterprise",
        "signal_type": "trend",
        "signal_label": "Embedded finance integration",
        "intensity_score": 7,
        "impact_score": 8,
        "evidence": "Product teams increasingly treat finance capabilities as composable APIs.",
    },
    {
        "sector": "Fintech Infrastructure",
        "segment": "Enterprise",
        "signal_type": "risk",
        "signal_label": "High compliance overhead",
        "intensity_score": 8,
        "impact_score": 9,
        "evidence": "Long procurement cycles and regulatory review slow rollout and expansion.",
    },
    {
        "sector": "Climate SaaS",
        "segment": "SMB",
        "signal_type": "demand",
        "signal_label": "ESG reporting automation",
        "intensity_score": 7,
        "impact_score": 8,
        "evidence": "SMBs need simpler reporting tools as supply-chain compliance expands.",
    },
    {
        "sector": "Climate SaaS",
        "segment": "SMB",
        "signal_type": "trend",
        "signal_label": "Operational sustainability analytics",
        "intensity_score": 6,
        "impact_score": 7,
        "evidence": "Customers want dashboards tied to cost savings rather than abstract ESG metrics.",
    },
    {
        "sector": "Climate SaaS",
        "segment": "SMB",
        "signal_type": "risk",
        "signal_label": "Budget sensitivity",
        "intensity_score": 8,
        "impact_score": 7,
        "evidence": "Smaller companies are cautious with recurring subscriptions for non-core tooling.",
    },
]


COMPETITORS = [
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "company": "OpsPilot",
        "positioning": "AI workflow orchestration for operations teams",
        "strength": "Fast implementation and workflow templates",
        "weakness": "Shallow governance features for regulated decisions",
        "pricing_tier": "Mid",
    },
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "company": "AgentFlow Cloud",
        "positioning": "Low-code multi-agent orchestration",
        "strength": "Strong speed-to-prototype and integrations",
        "weakness": "Limited executive reporting and poor financial controls",
        "pricing_tier": "Mid",
    },
    {
        "sector": "AI Operations",
        "segment": "Mid-market SaaS",
        "company": "ControlLoop AI",
        "positioning": "AI governance and approval workflows",
        "strength": "Clear compliance narrative and audit visibility",
        "weakness": "Longer onboarding and heavier enterprise-style setup",
        "pricing_tier": "High",
    },
    {
        "sector": "Fintech Infrastructure",
        "segment": "Enterprise",
        "company": "LedgerMesh",
        "positioning": "Unified reconciliation platform",
        "strength": "Deep finance process coverage",
        "weakness": "Slow implementation and high services dependency",
        "pricing_tier": "High",
    },
    {
        "sector": "Climate SaaS",
        "segment": "SMB",
        "company": "CarbonCanvas",
        "positioning": "Simple ESG dashboards for SMBs",
        "strength": "Friendly UX and faster activation",
        "weakness": "Weak benchmarking and limited integrations",
        "pricing_tier": "Low",
    },
]


def ensure_sample_data() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if not MARKET_SIGNALS_PATH.exists():
        pd.DataFrame(MARKET_SIGNALS).to_csv(MARKET_SIGNALS_PATH, index=False)
    if not COMPETITORS_PATH.exists():
        pd.DataFrame(COMPETITORS).to_csv(COMPETITORS_PATH, index=False)


def load_market_signals() -> pd.DataFrame:
    ensure_sample_data()
    return pd.read_csv(MARKET_SIGNALS_PATH)


def load_competitors() -> pd.DataFrame:
    ensure_sample_data()
    return pd.read_csv(COMPETITORS_PATH)
