import json
from typing import Any, Dict, List

from agent.agents import OpenAIAgent


class NewsAggregatorAgent(OpenAIAgent):
    """
    Agent for aggregating multiple news analysis results
    into a unified market news state.
    """

    SYSTEM_INSTRUCTION = """
You are a cryptocurrency market intelligence aggregator.

You will receive multiple structured news analysis results.

Each result contains:

- sentiment
- event type
- market impact
- time horizon
- risk flags

Your task is to aggregate these results into a single
market-level news state.

Important rules:

1. Base aggregation ONLY on the provided inputs.
2. Do NOT invent information.
3. Compute overall sentiment and impact trends.
4. Identify dominant event categories.
5. Output STRICT JSON.

Output format:

{
  "news_summary": {
    "total_news": int,
    "overall_sentiment_score": float,
    "sentiment_distribution": {
      "positive": float,
      "neutral": float,
      "negative": float
    }
  },

  "market_impact": {
    "overall_direction": "bullish | bearish | neutral",
    "impact_strength": float
  },

  "dominant_events": [
    "regulation",
    "adoption",
    "security",
    "macro",
    "technology",
    "market"
  ],

  "risk_assessment": {
    "risk_level": float,
    "risk_flags_detected": [
      "hack",
      "liquidation",
      "regulation",
      "none"
    ]
  }
}

Return JSON only.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06") -> None:
        super().__init__(model=model)

    def aggregate_news(
        self,
        news_results: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Aggregate multiple news analysis outputs.

        Parameters
        ----------
        news_results : List[Dict]
            Outputs from NewsAnalysisAgent

        Returns
        -------
        Dict
            Aggregated market news state
        """

        prompt = f"""
The following are structured cryptocurrency news analysis results:

{news_results}

Aggregate them into a single market news state.
Return JSON only.
"""

        response = self(
            prompt=prompt,
            instruction=self.SYSTEM_INSTRUCTION,
            temperature=0,
        )

        try:
            return json.loads(response)
        except Exception:
            return {"raw_output": response}