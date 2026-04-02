import pandas as pd
from binance.client import Client
from pathlib import Path
from tqdm import tqdm
import time

# ----------------- 配置 -----------------
API_KEY = "Bj7CUDO6oi7006yh9byXzCSSv4hjLsvsjYL1kTrTXWsqzP4qcb34jyR9PtOdUphr"
API_SECRET = "QeksRZ4on3h0RDw7JWqSGGmjTEVTdZNyYQDuEqe74YPAGZzONt8s5LK06WmZeM1D"
OUTPUT_FILE = Path(r"D:\python\kline_agents\data\kline\raw_databinance_top30_ohlc.csv")
START_DATE = "2023-01-01"
END_DATE = "2025-10-30"

# ----------------- 初始化 -----------------
client = Client(API_KEY, API_SECRET)

# ----------------- 获取前30交易对 -----------------
# 获取 USDT 市场交易对，按成交量排序
tickers = client.get_ticker()  # 获取所有交易对信息
usdt_pairs = [t for t in tickers if t["symbol"].endswith("USDT")]

# 按 24h 成交量排序，取前30
top30_pairs = sorted(usdt_pairs, key=lambda x: float(x["quoteVolume"]), reverse=True)[:30]
symbols = [x["symbol"] for x in top30_pairs]

print("Top 30 symbols:", symbols)

# ----------------- 检查已抓取数据 -----------------
if OUTPUT_FILE.exists():
    df_existing = pd.read_csv(OUTPUT_FILE)
    # 记录已抓取过的币种和日期
    existing_set = set(zip(df_existing["symbol"], df_existing["date"]))
else:
    df_existing = pd.DataFrame()
    existing_set = set()

# ----------------- 循环抓取数据 -----------------
all_data = []

for symbol in symbols:
    print(f"Fetching OHLC for {symbol}")
    # Binance 每次最多返回1000条 K 线，按日线抓取
    klines = client.get_historical_klines(
        symbol,
        Client.KLINE_INTERVAL_1DAY,
        START_DATE,
        END_DATE
    )

    for k in klines:
        date = pd.to_datetime(k[0], unit="ms").strftime("%Y-%m-%d")
        if (symbol, date) in existing_set:
            continue  # 已抓取过就跳过

        all_data.append({
            "symbol": symbol,
            "date": date,
            "open": float(k[1]),
            "high": float(k[2]),
            "low": float(k[3]),
            "close": float(k[4]),
            "volume": float(k[5])
        })

    # 每抓完一个币种休息 0.2 秒，避免请求过快
    time.sleep(0.2)

# ----------------- 保存数据 -----------------
if all_data:
    df_new = pd.DataFrame(all_data)
    if OUTPUT_FILE.exists():
        df_new = pd.concat([df_existing, df_new], ignore_index=True)
    df_new.to_csv(OUTPUT_FILE, index=False)
    print(f"Saved {len(all_data)} new rows to {OUTPUT_FILE}")
else:
    print("No new data to save.")
