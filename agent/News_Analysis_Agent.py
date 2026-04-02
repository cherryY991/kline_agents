import json
import re
from typing import Any, Dict

from agent.agents import OpenAIAgent


def safe_json_loads(text: str) -> Dict[str, Any]:
    """
    Robust JSON parser for LLM outputs.
    """
    try:
        return json.loads(text)
    except Exception:
        # 去掉 ```json ``` 包裹
        text = re.sub(r"```json|```", "", text)
        # 去掉多余换行
        text = text.strip()
        return json.loads(text)


class NewsAnalysisAgent(OpenAIAgent):
    """
    Agent for analyzing cryptocurrency news headlines and
    extracting structured market impact features.
    """

    SYSTEM_INSTRUCTION = """
You are a professional cryptocurrency market analyst.

You will receive a NEWS HEADLINE related to the crypto market.

Your task is to extract structured market impact signals.

Strict rules:

1. Only use information from the headline.
2. Do NOT fabricate facts.
3. Do NOT output explanations.
4. Output STRICT JSON only.

Numeric constraints:

- sentiment.score ∈ [-1, 1]
- market_impact.strength ∈ [0, 1]
- confidence ∈ [0, 1]

Definitions:

- sentiment.score:
    negative → -1
    neutral → 0
    positive → +1

- market_impact.strength:
    0 → no impact
    1 → extremely strong impact

- confidence:
    how certain the model is about the extraction

Output format:

{
  "sentiment": {
    "label": "positive | negative | neutral",
    "score": float
  },

  "event": {
    "type": "regulation | adoption | security | macro | market | technology | other",
    "asset": "BTC | ETH | market | specific_token | unknown"
  },

  "market_impact": {
    "direction": "bullish | bearish | neutral",
    "strength": float
  },

  "time_horizon": {
    "impact_duration": "short_term | medium_term | long_term"
  },

  "risk_flags": [
    "hack",
    "liquidation",
    "regulation"
  ],

  "confidence": float
}
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06") -> None:
        super().__init__(model=model)

    def analyze_news(
        self,
        headline: str,
    ) -> Dict[str, Any]:

        prompt = f"""
Analyze the following cryptocurrency news headline:

{headline}

Extract structured market impact features.
Return JSON only.
"""

        response = self(
            prompt=prompt,
            instruction=self.SYSTEM_INSTRUCTION,
            temperature=0,
        )

        try:
            return safe_json_loads(response)
        except Exception:
            return {
                "error": "json_parse_failed",
                "raw_output": response
            }


if __name__ == "__main__":
    agent = NewsAnalysisAgent()

    result = agent.analyze_news(
        "Bitcoin ordinals: Key risks and rewards for investors"
    )

    print(result)