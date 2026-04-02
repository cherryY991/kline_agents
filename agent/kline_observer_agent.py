import json
from typing import Dict

from agent.agents import OpenAIAgent


class KLineObserverAgent(OpenAIAgent):
    """
    Vision-Language Agent for extracting structured features
    from candlestick charts.

    This agent acts as an objective observer and does NOT provide
    investment advice or prediction.
    """

    SYSTEM_INSTRUCTION = """
You are a professional financial chart observer.

Your task is to extract STRUCTURED FEATURES from the candlestick chart.

Important rules:
1. Only describe observable visual features.
2. Do NOT predict future prices.
3. Do NOT provide trading advice.
4. Output STRICT JSON only.
5. Do NOT output explanations.

Output format:

{
  "trend": {
    "direction": "up | down | sideways",
    "strength": float,
    "slope": float
  },
  "candles": {
    "avg_body_ratio": float,
    "avg_upper_shadow_ratio": float,
    "avg_lower_shadow_ratio": float,
    "bullish_ratio": float
  },
  "volatility": {
    "price_range_ratio": float,
    "atr_proxy": float
  },
  "volume": {
    "volume_trend": "up | down | stable",
    "volume_spike": true | false
  },
  "patterns": [
    "doji",
    "hammer",
    "engulfing",
    "none"
  ]
}

Return JSON only.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06"):
        super().__init__(model=model)

    def analyze_kline(self, image_path: str) -> Dict:
        """
        Analyze candlestick chart and return structured features.

        Parameters
        ----------
        image_path : str
            Path to candlestick chart image.

        Returns
        -------
        Dict
            Structured candlestick features
        """

        prompt = """
Extract structural features from this candlestick chart.
Return only JSON.
"""

        response = self(
            prompt=prompt,
            instruction=self.SYSTEM_INSTRUCTION,
            vision_url=image_path,
            temperature=0,
        )

        try:
            return json.loads(response)
        except Exception:
            return {"raw_output": response}