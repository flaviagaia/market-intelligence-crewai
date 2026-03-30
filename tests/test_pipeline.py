from __future__ import annotations

import unittest

from src.pipeline import run_pipeline


class MarketIntelligencePipelineTest(unittest.TestCase):
    def test_pipeline_generates_briefing(self) -> None:
        briefing = run_pipeline()
        self.assertIn("runtime_mode", briefing)
        self.assertEqual(briefing["sector"], "AI Operations")
        self.assertGreaterEqual(briefing["signals_evaluated"], 1)
        self.assertGreaterEqual(briefing["competitors_evaluated"], 1)
        self.assertIn("recommendation", briefing["executive_summary_agent_output"])
        self.assertGreaterEqual(briefing["opportunity_score"], 0)


if __name__ == "__main__":
    unittest.main()
