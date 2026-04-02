from typing import Dict, Any


def optimize_portfolio(portfolio_decisions: Dict[str, Dict[str, Any]], max_total_weight: float = 0.8) -> Dict[str, Any]:
    """
    Optimize and normalize portfolio based on raw decision signals.

    Parameters
    ----------
    portfolio_decisions : dict
        Raw outputs from DecisionAgent for each coin.
    max_total_weight : float
        Maximum total allocation across all coins (<=1.0)

    Returns
    -------
    dict
        Optimized portfolio with normalized position weights.
        Format:
        {
            "BTC": {"action": "buy", "final_weight": 0.5, "risk_level": "medium"},
            "ETH": {"action": "hold", "final_weight": 0.0, "risk_level": "medium"},
            ...
        }
    """

    # Step 1: 收集所有 Buy 信号及其 confidence_score
    buy_signals = {symbol: data for symbol, data in portfolio_decisions.items() if data["action"] == "buy"}
    total_confidence = sum(data["confidence_score"] for data in buy_signals.values())

    optimized_portfolio = {}

    # Step 2: 按 confidence_score 加权归一化
    for symbol, data in portfolio_decisions.items():
        if data["action"] == "buy" and total_confidence > 0:
            weight = (data["confidence_score"] / total_confidence) * max_total_weight
        else:
            weight = 0.0
        optimized_portfolio[symbol] = {
            "action": data["action"],
            "final_weight": round(weight, 4),
            "risk_level": data["risk_level"],
            "confidence_score": data.get("confidence_score", 0)
        }

    return optimized_portfolio


# ==========================
# Usage Example
# ==========================
if __name__ == "__main__":
    raw_portfolio = {
        "BTC": {"action": "buy", "position_weight": 0.65, "risk_level": "medium", "confidence_score": 0.72},
        "ETH": {"action": "hold", "position_weight": 0.3, "risk_level": "medium", "confidence_score": 0.55},
        "SOL": {"action": "sell", "position_weight": 0.0, "risk_level": "high", "confidence_score": 0.4},
        "ADA": {"action": "buy", "position_weight": 0.4, "risk_level": "low", "confidence_score": 0.6}
    }

    optimized = optimize_portfolio(raw_portfolio, max_total_weight=0.8)
    from pprint import pprint

    pprint(optimized)