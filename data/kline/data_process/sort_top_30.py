import pandas as pd

# ------------------------
# 排名前 50 的币种顺序（从你提供的图片或文本中整理）
# 注意：请确保名称与 CSV 中的 gecko_name 列一致
top50_coins = [
    "Bitcoin", "Ethereum", "Tether", "XRP", "BNB", "USDC", "Solana", "TRON",
    "Lido Staked Ether", "Dogecoin", "Figure Heloc", "Cardano", "WhiteBIT Coin",
    "Wrapped stETH", "Wrapped Bitcoin", "Bitcoin Cash", "Wrapped Beacon ETH",
    "USDS", "Binance Bridged USDT", "LEO Token", "Chainlink", "Hyperliquid",
    "WETH", "Stellar", "Monero", "Wrapped eETH", "Ethena USDe", "Coinbase Wrapped BTC",
    "Litecoin", "Zcash", "Hedera", "Avalanche", "Sui", "Shiba Inu", "Dai",
    "sUSDS", "World Liberty Financial", "Ethena Staked USDe", "PayPal USD",
    "USDTO", "Cronos", "Toncoin", "Uniswap", "Polkadot", "Mantle", "Canton",
    "USD1", "Bittensor", "Aave", "Bitget Token"
]

count = 0
# ------------------------
# 读取之前生成的 weekly_kline_data.csv
df = pd.read_csv(r"D:\python\kline_agents\data\kline\raw_data\weekly_kline_data_all.csv", encoding="utf-8-sig")

# ------------------------
# 按照 top50_coins 顺序筛选，最多取前 30 个存在的币种
selected_coins = []
for coin in top50_coins:
    if coin in df["gecko_name"].unique():
        selected_coins.append(coin)
        count += 1
    if len(selected_coins) >= 30:
        break

# ------------------------
# 保留这些币种的数据
filtered_df = df[df["gecko_name"].isin(selected_coins)].copy()

# ------------------------
# 按 top50 顺序排序
filtered_df["rank_order"] = filtered_df["gecko_name"].apply(lambda x: selected_coins.index(x))
filtered_df = filtered_df.sort_values(["rank_order", "start_date"]).drop(columns=["rank_order"])

# ------------------------
# 保存筛选后的 CSV
filtered_df.to_csv(r"D:\python\kline_agents\data\kline\raw_data\weekly_kline_data_top_30.csv", index=False, encoding="utf-8-sig")
print(f"已筛选并保存,共包含 {count} 个币种的数据到 weekly_kline_data_top_30.csv")
