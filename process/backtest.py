"""
Research-grade Backtest & Evaluation Framework
Supports multi-asset portfolio, benchmark comparison, FF3 regression, and full performance metrics.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import statsmodels.api as sm
from typing import Dict, Any

TRADING_DAYS = 252  # 可改为365如果用daily数据


def backtest_portfolio(
        daily_prices: pd.DataFrame,
        daily_portfolio: pd.DataFrame,
        risk_free_rate: pd.Series = None,
        benchmark_prices: pd.DataFrame = None,
        fama_french_factors: pd.DataFrame = None
) -> Dict[str, Any]:
    """
    Backtest a multi-asset portfolio using daily prices and weights, with extended metrics.

    Parameters
    ----------
    daily_prices : pd.DataFrame
        Historical prices, index=date, columns=assets
    daily_portfolio : pd.DataFrame
        Portfolio daily weights, same shape as daily_prices
    risk_free_rate : pd.Series, optional
        Daily risk-free rate, same index as daily_prices, default 0
    benchmark_prices : pd.DataFrame, optional
        Benchmark price series to compare
    fama_french_factors : pd.DataFrame, optional
        DataFrame with columns ['Mkt-RF','SMB','HML','RF'] for FF3 regression

    Returns
    -------
    dict
        Portfolio performance metrics, plots, and factor regression
    """

    # 0. 默认无风险利率
    if risk_free_rate is None:
        risk_free_rate = pd.Series(0, index=daily_prices.index)

    # 1. 计算每日收益率
    daily_returns = daily_prices.pct_change().fillna(0)

    # 2. 组合每日收益率
    portfolio_returns = (daily_portfolio.shift(1) * daily_returns).sum(axis=1)

    # 3. 累计收益
    cumulative_returns = (1 + portfolio_returns).cumprod() - 1

    # 4. 年化收益 & 波动率
    N = len(portfolio_returns)
    annualized_return = (1 + cumulative_returns[-1]) ** (TRADING_DAYS / N) - 1
    annualized_vol = portfolio_returns.std() * np.sqrt(TRADING_DAYS)

    # 5. 最大回撤
    rolling_max = cumulative_returns.cummax()
    drawdown = rolling_max - cumulative_returns
    max_drawdown = drawdown.max()

    # 6. Sortino Ratio
    downside = portfolio_returns[portfolio_returns < 0]
    annualized_downside_vol = downside.std() * np.sqrt(TRADING_DAYS)
    sortino_ratio = (
                                annualized_return - risk_free_rate.mean()) / annualized_downside_vol if annualized_downside_vol > 0 else np.nan

    # 7. 夏普比率
    sharpe_ratio = (annualized_return - risk_free_rate.mean()) / annualized_vol if annualized_vol > 0 else np.nan

    # 8. Calmar Ratio
    calmar_ratio = annualized_return / max_drawdown if max_drawdown > 0 else np.nan

    # 9. 单资产贡献度
    coin_contributions = (daily_portfolio * daily_returns).mean() * TRADING_DAYS

    # 10. Benchmark 对比
    benchmark_cum = None
    if benchmark_prices is not None:
        benchmark_returns = benchmark_prices.pct_change().fillna(0)
        benchmark_cum = (1 + benchmark_returns).cumprod() - 1
        info_ratio = ((portfolio_returns - benchmark_returns).mean() * TRADING_DAYS) / (
                    (portfolio_returns - benchmark_returns).std() * np.sqrt(TRADING_DAYS))
    else:
        info_ratio = None

    # 11. 绘图
    plt.figure(figsize=(12, 5))
    plt.plot(cumulative_returns, label="Portfolio")
    if benchmark_cum is not None:
        plt.plot(benchmark_cum, label="Benchmark", linestyle="--")
    plt.plot(rolling_max, label="Rolling Max", linestyle=":", alpha=0.7)
    plt.fill_between(cumulative_returns.index, cumulative_returns, rolling_max, color='red', alpha=0.1,
                     label="Drawdown")
    plt.title("Portfolio Performance & Drawdown")
    plt.xlabel("Date")
    plt.ylabel("Cumulative Return")
    plt.legend()
    plt.grid(True)
    plt.show()

    # 12. Fama-French 三因子回归
    ff_model_summary = None
    if fama_french_factors is not None:
        # 对齐数据
        ff_aligned = pd.concat([portfolio_returns, fama_french_factors], axis=1).dropna()
        y = ff_aligned.iloc[:, 0] - ff_aligned['RF']
        X = ff_aligned[['Mkt-RF', 'SMB', 'HML']]
        X = sm.add_constant(X)
        ff_model = sm.OLS(y, X).fit()
        ff_model_summary = ff_model.summary()

    # 13. 返回字典
    performance = {
        "annualized_return": annualized_return,
        "annualized_volatility": annualized_vol,
        "sharpe_ratio": sharpe_ratio,
        "sortino_ratio": sortino_ratio,
        "calmar_ratio": calmar_ratio,
        "max_drawdown": max_drawdown,
        "coin_contributions": coin_contributions.to_dict(),
        "daily_portfolio_returns": portfolio_returns,
        "cumulative_returns": cumulative_returns,
        "information_ratio": info_ratio,
        "ff3_regression": ff_model_summary
    }

    return performance


# ==========================
# Usage Example
# ==========================
if __name__ == "__main__":
    # 模拟历史价格
    dates = pd.date_range("2024-01-01", "2024-12-31")
    np.random.seed(42)
    daily_prices = pd.DataFrame({
        "BTC": 50000 * (1 + np.cumsum(np.random.randn(len(dates)) * 0.01) / 100),
        "ETH": 4000 * (1 + np.cumsum(np.random.randn(len(dates)) * 0.01) / 100),
        "SOL": 150 * (1 + np.cumsum(np.random.randn(len(dates)) * 0.01) / 100)
    }, index=dates)

    # 假设每天的仓位来自 optimized_portfolio
    daily_portfolio = pd.DataFrame({
        "BTC": 0.5,
        "ETH": 0.3,
        "SOL": 0.2
    }, index=dates)

    # 模拟 Benchmark
    benchmark_prices = pd.DataFrame({
        "BTC": 50000 * (1 + np.cumsum(np.random.randn(len(dates)) * 0.01) / 100),
    }, index=dates)

    # 模拟 Fama-French 因子
    fama_french_factors = pd.DataFrame({
        "Mkt-RF": np.random.randn(len(dates)) * 0.001,
        "SMB": np.random.randn(len(dates)) * 0.001,
        "HML": np.random.randn(len(dates)) * 0.001,
        "RF": np.zeros(len(dates))
    }, index=dates)

    # 回测
    performance = backtest_portfolio(daily_prices, daily_portfolio, benchmark_prices=benchmark_prices,
                                     fama_french_factors=fama_french_factors)

    # 输出指标
    from pprint import pprint

    pprint({
        "Annualized Return": performance["annualized_return"],
        "Annualized Volatility": performance["annualized_volatility"],
        "Sharpe Ratio": performance["sharpe_ratio"],
        "Sortino Ratio": performance["sortino_ratio"],
        "Calmar Ratio": performance["calmar_ratio"],
        "Max Drawdown": performance["max_drawdown"],
        "Information Ratio": performance["information_ratio"],
        "Coin Contributions": performance["coin_contributions"],
        "FF3 Regression Summary": performance["ff3_regression"]
    })