import json
from typing import Any, Dict


class MarketFactorAnalystAgent(OpenAIAgent):
    """
    Agent for analyzing cryptocurrency market factors
    (on-chain, macro, derivatives) and producing structured
    market factor state for decision making.
    """

    SYSTEM_INSTRUCTION = """
You are a professional cryptocurrency market analyst.

You will receive structured market data including:
- price history (OHLC)
- market capitalization
- BTC dominance
- trading volume and changes
- funding rate, open interest, liquidations
- stablecoin inflow/outflow
- fear & greed index

Your task is to convert these raw market factors into a
single structured market factor state.

Important rules:
1. Only use the data provided.
2. Do NOT fabricate any data.
3. Output a STRICT JSON.
4. Include trend, risk, liquidity, leverage, sentiment, and bullish/bearish scores.

Output format:

{
  "market_regime": {
    "trend_regime": "bull | bear | sideways",
    "risk_environment": "risk_on | risk_off | neutral"
  },

  "liquidity_state": {
    "liquidity_level": "high | medium | low",
    "capital_flow": "inflow | outflow | neutral"
  },

  "derivatives_signal": {
    "leverage_level": "high | normal | low",
    "liquidation_risk": float
  },

  "sentiment_state": {
    "market_sentiment": "greed | neutral | fear",
    "sentiment_score": float
  },

  "market_factor_score": {
    "bullish_score": float,
    "bearish_score": float
  }
}

Return JSON only.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06") -> None:
        super().__init__(model=model)

    def analyze_market_factors(
        self,
        market_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Analyze market factors and produce a structured market factor state.

        Parameters
        ----------
        market_data : Dict
            Dictionary containing market factors, e.g.:
            {
                "price_history": [...],
                "market_cap": 2.1e12,
                "btc_dominance": 52.3,
                "volume_change_24h": 0.12,
                "funding_rate": 0.015,
                "open_interest_change": 0.08,
                "liquidations_24h": 120000000,
                "stablecoin_inflow": 350000000,
                "fear_greed_index": 72
            }

        Returns
        -------
        Dict
            Structured market factor state JSON
        """

        prompt = f"""
Analyze the following cryptocurrency market data:

{market_data}

Convert it into a structured market factor state.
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