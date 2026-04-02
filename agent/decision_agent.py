import json
from typing import Any, Dict

from agent.agents import OpenAIAgent


class DecisionAgent(OpenAIAgent):
    """
    Multi-agent decision maker.
    Integrates outputs from:
    - KLineObserverAgent
    - NewsAggregatorAgent
    - MarketFactorAnalystAgent
    - CryptoFactorAnalystAgent
    and generates final trading signal and position.
    """

    SYSTEM_INSTRUCTION = """
You are a professional cryptocurrency trading decision agent.

You will receive structured inputs from multiple agents:
1. Technical signals from KLineObserverAgent
2. News sentiment from NewsAggregatorAgent
3. Market factors from MarketFactorAnalystAgent
4. Crypto-specific factors from CryptoFactorAnalystAgent

Your task:
- Combine all signals into a single coherent trading decision per asset.
- Provide:
  - action: buy | sell | hold
  - position_weight: float [0.0, 1.0] indicating suggested allocation
  - risk_level: low | medium | high
  - confidence_score: float [0.0, 1.0] indicating overall confidence
- Use the data provided only, do not fabricate extra data.

Output strictly in JSON format.
"""

    def __init__(self, model: str = "gpt-4o-2024-08-06"):
        super().__init__(model=model)

    def make_decision(
        self,
        symbol: str,
        technical_data: Dict[str, Any],
        news_data: Dict[str, Any],
        market_factors: Dict[str, Any],
        crypto_factors: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generate a trading decision based on multiple agent outputs.

        Parameters
        ----------
        symbol : str
            Coin symbol
        technical_data : dict
            Output from KLineObserverAgent
        news_data : dict
            Output from NewsAggregatorAgent
        market_factors : dict
            Output from MarketFactorAnalystAgent
        crypto_factors : dict
            Output from CryptoFactorAnalystAgent

        Returns
        -------
        dict
            JSON with action, position_weight, risk_level, confidence_score
        """

        prompt = f"""
Symbol: {symbol}

Technical Data:
{technical_data}

News Data:
{news_data}

Market Factors:
{market_factors}

Crypto Factors:
{crypto_factors}

Based on these inputs, generate a trading decision.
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
    technical_data_example = {"trend": "bull", "kline_pattern": "hammer"}
    news_data_example = {"sentiment_score": 0.7, "top_headlines": 5}
    market_factors_example = {
        "market_regime": {"trend_regime": "bull", "risk_environment": "risk_on"},
        "liquidity_state": {"liquidity_level": "high", "capital_flow": "inflow"},
        "derivatives_signal": {"leverage_level": "normal", "liquidation_risk": 0.45},
        "sentiment_state": {"market_sentiment": "greed", "sentiment_score": 0.72},
        "market_factor_score": {"bullish_score": 0.68, "bearish_score": 0.32},
    }
    crypto_factors_example = {
        "symbol": "BTC",
        "leverage_risk_score": 0.4,
        "liquidation_risk_score": 0.38,
        "liquidity_score": 0.85,
        "market_structure_score": 0.55,
        "composite_score": 0.63,
    }

    decision_agent = DecisionAgent()
    decision = decision_agent.make_decision(
        symbol="BTC",
        technical_data=technical_data_example,
        news_data=news_data_example,
        market_factors=market_factors_example,
        crypto_factors=crypto_factors_example,
    )

    print(decision)