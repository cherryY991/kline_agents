import json
from typing import Any, Dict

from agent.agents import OpenAIAgent


class TechnicalAnalysisAgent(OpenAIAgent):
    """
    Agent for performing technical analysis based on
    structured candlestick features extracted by the
    KLineObserverAgent.
    """

    SYSTEM_INSTRUCTION = """
You are a professional quantitative technical analyst.

You receive STRUCTURED candlestick features extracted
from a candlestick chart.

Your task is to perform technical analysis using these
features.

Important rules:

1. Base your reasoning ONLY on the provided features.
2. Do NOT hallucinate missing information.
3. Do NOT describe the image itself.
4. Output STRICT JSON.
5. Provide structured technical analysis.

Output format:

{
  "trend_analysis": {
    "trend_direction": "bullish | bearish | neutral",
    "trend_strength": float
  },

  "momentum_analysis": {
    "momentum": "strong | moderate | weak",
    "bullish_pressure": float,
    "bearish_pressure": float
  },

  "volatility_analysis": {
    "volatility_level": "high | medium | low",
    "risk_level": float
  },

  "pattern_analysis": {
    "dominant_pattern": "hammer | doji | engulfing | none",
    "pattern_signal": "bullish | bearish | neutral"
  },

  "trading_signal": {
    "signal": "buy | sell | hold",
    "confidence": float
  }
}

Return JSON only.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06") -> None:
        super().__init__(model=model)

    def analyze_features(
        self,
        kline_features: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Perform technical analysis using structured
        candlestick features.

        Parameters
        ----------
        kline_features : Dict
            Structured output from KLineObserverAgent

        Returns
        -------
        Dict
            Technical analysis results
        """

        prompt = f"""
The following are structured candlestick features:

{kline_features}

Perform technical analysis based on these features.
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