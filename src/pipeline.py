from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from statistics import mean

import pandas as pd

from .sample_data import load_competitors, load_market_signals


PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
BRIEFING_PATH = PROCESSED_DIR / "market_briefing.json"


try:
    from crewai import Agent, Crew, Process, Task  # type: ignore

    CREWAI_AVAILABLE = True
except Exception:
    Agent = Crew = Process = Task = None
    CREWAI_AVAILABLE = False


@dataclass
class BriefingRequest:
    sector: str
    segment: str
    business_goal: str


def _build_agent_specs() -> list[dict[str, str]]:
    return [
        {
            "name": "Research Agent",
            "role": "Market Research Specialist",
            "goal": "Synthesize demand and market adoption signals.",
            "backstory": "Experienced analyst focused on turning fragmented market evidence into a clear demand narrative.",
        },
        {
            "name": "Competitor Agent",
            "role": "Competitive Intelligence Specialist",
            "goal": "Map competitive landscape and identify whitespace opportunities.",
            "backstory": "Operator used to benchmarking vendors and surfacing exploitable product gaps.",
        },
        {
            "name": "Trend Agent",
            "role": "Trend and Opportunity Analyst",
            "goal": "Highlight emerging patterns and growth vectors for the target market.",
            "backstory": "Strategist specializing in product signals, adoption curves, and market timing.",
        },
        {
            "name": "Risk Agent",
            "role": "Strategic Risk Analyst",
            "goal": "Identify friction points, execution risks, and adoption blockers.",
            "backstory": "Analyst known for pressure-testing opportunity narratives before investment decisions.",
        },
        {
            "name": "Executive Summary Agent",
            "role": "Executive Briefing Lead",
            "goal": "Consolidate the work of specialists into a decision-oriented summary.",
            "backstory": "Senior operator who translates analysis into focused recommendations for leadership.",
        },
    ]


def _initialize_crewai_runtime() -> dict[str, object]:
    specs = _build_agent_specs()
    if not CREWAI_AVAILABLE:
        return {
            "runtime": "deterministic_fallback",
            "agents": specs,
            "process": "sequential",
        }

    agents = [
        Agent(
            role=spec["role"],
            goal=spec["goal"],
            backstory=spec["backstory"],
            verbose=False,
            allow_delegation=False,
        )
        for spec in specs
    ]

    tasks = [
        Task(
            description=f"Deliver the responsibility of {spec['name']}.",
            expected_output=f"Structured output covering {spec['goal']}",
            agent=agent,
        )
        for spec, agent in zip(specs, agents)
    ]

    crew = Crew(
        agents=agents,
        tasks=tasks,
        process=Process.sequential,
        verbose=False,
    )

    return {
        "runtime": "crewai",
        "agents": specs,
        "process": "sequential",
        "crew": crew,
    }


def _select_context(dataframe: pd.DataFrame, request: BriefingRequest) -> pd.DataFrame:
    filtered = dataframe[
        (dataframe["sector"] == request.sector) & (dataframe["segment"] == request.segment)
    ].copy()
    if filtered.empty:
        filtered = dataframe[dataframe["sector"] == request.sector].copy()
    if filtered.empty:
        filtered = dataframe.copy()
    return filtered


def _score_opportunity(signals: pd.DataFrame) -> float:
    demand_scores = signals.loc[signals["signal_type"].isin(["demand", "adoption", "trend"]), "impact_score"]
    risk_scores = signals.loc[signals["signal_type"] == "risk", "impact_score"]
    demand_component = demand_scores.mean() if not demand_scores.empty else 0
    risk_component = risk_scores.mean() if not risk_scores.empty else 0
    return round(max(min((demand_component * 0.75) + 2 - (risk_component * 0.25), 10), 0), 2)


def _research_analysis(signals: pd.DataFrame) -> dict[str, object]:
    demand_signals = signals[signals["signal_type"].isin(["demand", "adoption"])]
    return {
        "headline": "Demand is building through operational AI adoption and low-friction experimentation.",
        "evidence_count": int(demand_signals.shape[0]),
        "top_signals": demand_signals.sort_values("impact_score", ascending=False)
        .head(3)[["signal_label", "evidence", "impact_score"]]
        .to_dict(orient="records"),
    }


def _competitor_analysis(competitors: pd.DataFrame) -> dict[str, object]:
    whitespace = []
    for _, row in competitors.iterrows():
        whitespace.append(
            f"{row['company']} is strong in {row['strength'].lower()}, but exposes whitespace around {row['weakness'].lower()}."
        )
    return {
        "competitor_count": int(competitors.shape[0]),
        "companies": competitors[["company", "positioning", "pricing_tier"]].to_dict(orient="records"),
        "whitespace": whitespace[:3],
    }


def _trend_analysis(signals: pd.DataFrame) -> dict[str, object]:
    trend_signals = signals[signals["signal_type"].isin(["trend", "adoption", "demand"])].copy()
    avg_intensity = round(float(trend_signals["intensity_score"].mean()), 2) if not trend_signals.empty else 0
    return {
        "average_intensity": avg_intensity,
        "patterns": trend_signals.sort_values("intensity_score", ascending=False)
        .head(3)[["signal_label", "evidence"]]
        .to_dict(orient="records"),
    }


def _risk_analysis(signals: pd.DataFrame) -> dict[str, object]:
    risk_signals = signals[signals["signal_type"] == "risk"].copy()
    return {
        "risk_count": int(risk_signals.shape[0]),
        "key_risks": risk_signals.sort_values("impact_score", ascending=False)
        .head(3)[["signal_label", "evidence", "impact_score"]]
        .to_dict(orient="records"),
    }


def _executive_summary(request: BriefingRequest, opportunity_score: float, research: dict, competitor: dict, trends: dict, risks: dict) -> dict[str, object]:
    recommendation = "Proceed with focused market entry experiments." if opportunity_score >= 6.5 else "Validate demand further before scaling."
    summary = (
        f"For {request.sector} in the {request.segment} segment, the combined agent view points to an opportunity score "
        f"of {opportunity_score}/10. Demand signals are active, but competitive and governance risks require a targeted go-to-market motion."
    )
    return {
        "recommendation": recommendation,
        "summary": summary,
        "business_goal": request.business_goal,
        "next_steps": [
            "Test the value proposition with a narrow pilot offer.",
            "Differentiate on visibility, executive reporting, and governance controls.",
            "Prepare pricing and packaging against the competitor mid-tier baseline.",
        ],
        "confidence": round(mean([len(research["top_signals"]), competitor["competitor_count"], trends["average_intensity"], risks["risk_count"]]) / 2.5, 2),
    }


def run_pipeline(
    sector: str = "AI Operations",
    segment: str = "Mid-market SaaS",
    business_goal: str = "Assess whether this market is attractive for a focused entry strategy.",
) -> dict[str, object]:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    request = BriefingRequest(sector=sector, segment=segment, business_goal=business_goal)
    runtime = _initialize_crewai_runtime()
    signals = _select_context(load_market_signals(), request)
    competitors = _select_context(load_competitors(), request)

    research = _research_analysis(signals)
    competitor = _competitor_analysis(competitors)
    trends = _trend_analysis(signals)
    risks = _risk_analysis(signals)
    opportunity_score = _score_opportunity(signals)
    executive = _executive_summary(request, opportunity_score, research, competitor, trends, risks)

    briefing = {
        "runtime_mode": runtime["runtime"],
        "process": runtime["process"],
        "agent_count": len(runtime["agents"]),
        "sector": request.sector,
        "segment": request.segment,
        "business_goal": request.business_goal,
        "signals_evaluated": int(signals.shape[0]),
        "competitors_evaluated": int(competitors.shape[0]),
        "opportunity_score": opportunity_score,
        "research_agent_output": research,
        "competitor_agent_output": competitor,
        "trend_agent_output": trends,
        "risk_agent_output": risks,
        "executive_summary_agent_output": executive,
    }

    BRIEFING_PATH.write_text(json.dumps(briefing, indent=2), encoding="utf-8")
    return briefing
