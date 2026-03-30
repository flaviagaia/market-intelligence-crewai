from __future__ import annotations

from src.pipeline import run_pipeline


def main() -> None:
    briefing = run_pipeline()
    print("Market Intelligence CrewAI")
    print("-------------------------------------")
    print(f"runtime_mode: {briefing['runtime_mode']}")
    print(f"sector: {briefing['sector']}")
    print(f"segment: {briefing['segment']}")
    print(f"signals_evaluated: {briefing['signals_evaluated']}")
    print(f"competitors_evaluated: {briefing['competitors_evaluated']}")
    print(f"opportunity_score: {briefing['opportunity_score']}")
    print(
        f"recommendation: {briefing['executive_summary_agent_output']['recommendation']}"
    )


if __name__ == "__main__":
    main()
