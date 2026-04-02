import pprint

from agent.kline_observer_agent import KLineObserverAgent
from agent.news_aggregator_agent import NewsAggregatorAgent
from agent.market_factor_agent import MarketFactorAnalystAgent
from agent.crypto_factor_agent import CryptoFactorAnalystAgent
from agent.decision_agent import DecisionAgent

# 示例币种列表
coins = ["BTC", "ETH", "SOL"]

# 初始化所有 agent
kline_agent = KLineObserverAgent()
news_agent = NewsAggregatorAgent()
market_agent = MarketFactorAnalystAgent()
crypto_agent = CryptoFactorAnalystAgent()
decision_agent = DecisionAgent()

# 存放最终组合决策
portfolio_decisions = {}

for symbol in coins:
    # =========================
    #  技术面 K线分析
    # =========================
    technical_data = kline_agent.analyze_kline(symbol=symbol)
    # 示例输出: {"trend": "bull", "pattern": "hammer"}

    # =========================
    #  新闻分析
    # =========================
    news_data = news_agent.aggregate_news(symbol=symbol)
    # 示例输出: {"sentiment_score": 0.7, "top_headlines": 5}

    # =========================
    #  市场因子分析
    # =========================
    market_factors = market_agent.analyze_market_factors(
        market_data={
            "price_history": technical_data.get("price_history", []),
            "market_cap": 2e12,
            "btc_dominance": 52.3,
            "volume_change_24h": 0.12,
            "funding_rate": 0.015,
            "open_interest_change": 0.08,
            "liquidations_24h": 120_000_000,
            "stablecoin_inflow": 350_000_000,
            "fear_greed_index": 72
        }
    )

    # =========================
    # Crypto 特有因子分析
    # =========================
    crypto_factors = crypto_agent.analyze_factors(
        crypto_data={
            "symbol": symbol,
            "btc_dominance": 52.3,
            "funding_rate": 0.015,
            "liquidations_24h": 120_000_000,
            "stablecoin_inflow": 350_000_000
        }
    )

    # =========================
    # 决策 Agent
    # =========================
    decision = decision_agent.make_decision(
        symbol=symbol,
        technical_data=technical_data,
        news_data=news_data,
        market_factors=market_factors,
        crypto_factors=crypto_factors
    )

    portfolio_decisions[symbol] = decision

# =========================
# 组合仓位分配表
# =========================
print("=== Multi-Asset Portfolio Decision Table ===")
pprint.pprint(portfolio_decisions)