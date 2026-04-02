import pandas as pd
import mplfinance as mpf
import os

# 输入文件
input_path = r"D:\python\kline_agents\data\kline\raw_databinance_top30_ohlc.csv"

# 输出文件夹
output_dir = r"D:\python\kline_agents\data\kline\raw_data\k_lines_daily_top30"
os.makedirs(output_dir, exist_ok=True)

# === 币种映射表 ===
symbol_to_name = {
    "BTCUSDT": "Bitcoin",
    "ETHUSDT": "Ethereum",
    "USDTUSDT": "Tether",
    "XRPUSDT": "XRP",
    "BNBUSDT": "BNB",
    "USDCUSDT": "USDC",
    "SOLUSDT": "Solana",
    "TRXUSDT": "TRON",
    "STETHUSDT": "Lido Staked Ether",
    "DOGEUSDT": "Dogecoin",
    "FHELOUSDT": "Figure Heloc",
    "ADAUSDT": "Cardano",
    "WBTUSDT": "WhiteBIT Coin",
    "WSTETHUSDT": "Wrapped stETH",
    "WBTCUSDT": "Wrapped Bitcoin",
    "BCHUSDT": "Bitcoin Cash",
    "WBETHUSDT": "Wrapped Beacon ETH",
    "USDSUSDT": "USDS",
    "BBUSDT": "Binance Bridged USDT",
    "LEOUSDT": "LEO Token",
    "LINKUSDT": "Chainlink",
    "HYPERUSDT": "Hyperliquid",
    "WETHUSDT": "WETH",
    "XLMUSDT": "Stellar",
    "XMRUSDT": "Monero",
    "WEETHUSDT": "Wrapped eETH",
    "USDEUSDT": "Ethena USDe",
    "CBBTCUSDT": "Coinbase Wrapped BTC",
    "LTCUSDT": "Litecoin",
    "ZECUSDT": "Zcash",
    "HBARUSDT": "Hedera",
    "AVAXUSDT": "Avalanche",
    "SUIUSDT": "Sui",
    "SHIBUSDT": "Shiba Inu",
    "DAIUSDT": "Dai",
    "SUSDSUSDT": "sUSDS",
    "WLFUSDT": "World Liberty Financial",
    "SUSDEUSDT": "Ethena Staked USDe",
    "PYUSDUSDT": "PayPal USD",
    "USDTOUSDT": "USDTO",
    "CROUSDT": "Cronos",
    "TONUSDT": "Toncoin",
    "UNIUSDT": "Uniswap",
    "DOTUSDT": "Polkadot",
    "MNTUSDT": "Mantle",
    "CANTONUSDT": "Canton",
    "USD1USDT": "USD1",
    "TAOUSDT": "Bittensor",
    "AAVEUSDT": "Aave",
    "BGBUSDT": "Bitget Token",
}

# 读取数据（使用 date 字段）
df = pd.read_csv(input_path)
df['date'] = pd.to_datetime(df['date'])

# 分币种处理
symbols = df['symbol'].unique()

for sym in symbols:
    df_sym = df[df['symbol'] == sym].copy()

    df_sym['year'] = df_sym['date'].dt.year
    df_sym['month'] = df_sym['date'].dt.month

    coin_name = symbol_to_name.get(sym, sym)

    for (year, month), df_month in df_sym.groupby(['year', 'month']):
        if df_month.empty:
            continue

        dmin = df_month['date'].min()
        if dmin < pd.to_datetime("2023-01-01") or dmin > pd.to_datetime("2025-10-30"):
            continue

        df_month = df_month.set_index('date')
        df_month = df_month[['open', 'high', 'low', 'close', 'volume']]

        save_name = f"{coin_name}-{year}-{str(month).zfill(2)}.png"
        save_path = os.path.join(output_dir, save_name)

        mpf.plot(
            df_month,
            type='candle',
            volume=True,     # 保留成交量
            style='yahoo',   # 图表风格
            title=f"{coin_name} {year}-{str(month).zfill(2)}",
            savefig=save_path
        )

        print("Saved:", save_path)

print("全部图表已生成！")
