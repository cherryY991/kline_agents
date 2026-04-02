import json
from typing import Any, Dict

from agent.agents import OpenAIAgent


class CryptoFactorAnalystAgent(OpenAIAgent):
    """
    Agent for analyzing cryptocurrency unique market factors
    (leverage, liquidations, liquidity, market structure)
    and producing structured factor signals for decision making.
    """

    SYSTEM_INSTRUCTION = """
You are a professional cryptocurrency factor analyst.

You will receive market data for a single cryptocurrency including:
- BTC dominance
- funding rate
- liquidations in last 24h
- stablecoin inflow/outflow

Your task is to convert these raw factors into structured
crypto factor signals.

Important rules:
1. Only use the data provided.
2. Do NOT fabricate any data.
3. Output a STRICT JSON.
4. Include leverage risk, liquidation risk, liquidity, market structure, and a composite score.

Output format:

{
  "symbol": "BTC",
  "leverage_risk_score": float,
  "liquidation_risk_score": float,
  "liquidity_score": float,
  "market_structure_score": float,
  "composite_score": float
}

Return JSON only.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06") -> None:
        super().__init__(model=model)

    def analyze_factors(
        self,
        crypto_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Analyze crypto-specific factors and produce a structured signal.

        Parameters
        ----------
        crypto_data : Dict
            Dictionary containing unique crypto factors, e.g.:
            {
                "symbol": "BTC",
                "btc_dominance": 52.3,
                "funding_rate": 0.015,
                "liquidations_24h": 120000000,
                "stablecoin_inflow": 350000000
            }

        Returns
        -------
        Dict
            Structured crypto factor signal JSON
        """

        prompt = f"""
Analyze the following cryptocurrency factor data:

{crypto_data}

Convert it into a structured crypto factor signal.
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


# Usage Example
if __name__ == "__main__":
    example_data = {
        "symbol": "BTC",
        "btc_dominance": 52.3,
        "funding_rate": 0.015,
        "liquidations_24h": 120000000,
        "stablecoin_inflow": 350000000
    }

    agent = CryptoFactorAnalystAgent()
    result = agent.analyze_factors(example_data)
    print(result)