import pandas as pd
import os
from agent.News_Analysis_Agent import NewsAnalysisAgent

folder_path = r"D:\python\kline_agents\data\news\news_data\news_titles\cointelegraph"
output_file = r"D:\python\kline_agents\data\agent_output\news_analyst_rawnews_analysis.csv"

agent = NewsAnalysisAgent()


if os.path.exists(output_file):
    existing_df = pd.read_csv(output_file, encoding="utf-8")
    # 已处理的 (date, headline) 集合
    processed_set = set(zip(existing_df["date"], existing_df["headline"]))
else:
    existing_df = pd.DataFrame()
    processed_set = set()


files = sorted([f for f in os.listdir(folder_path) if f.endswith(".csv")])

results = []


for file in files:
    file_path = os.path.join(folder_path, file)
    # 提取日期
    date_str = file.replace(".csv", "")
    date = pd.to_datetime(date_str).date()

    df = pd.read_csv(file_path, encoding="utf-8")

    # 只取标题
    titles = df["title"].dropna().tolist()

    for title in titles:
        # 跳过已处理过的新闻
        if (str(date), title) in processed_set:
            continue

        try:
            analysis = agent.analyze_news(title)

            row = {
                "date": date,
                "headline": title,
                "sentiment_label": analysis.get("sentiment", {}).get("label"),
                "sentiment_score": analysis.get("sentiment", {}).get("score"),
                "event_type": analysis.get("event", {}).get("type"),
                "asset": analysis.get("event", {}).get("asset"),
                "direction": analysis.get("market_impact", {}).get("direction"),
                "impact_strength": analysis.get("market_impact", {}).get("strength"),
                "time_horizon": analysis.get("time_horizon", {}).get("impact_duration"),
                "risk_flags": ",".join(analysis.get("risk_flags", [])),
                "confidence": analysis.get("confidence"),
            }

        except Exception as e:
            row = {
                "date": date,
                "headline": title,
                "error": str(e)
            }

        results.append(row)

if not existing_df.empty:
    results_df = pd.DataFrame(results)
    result_df = pd.concat([existing_df, results_df], ignore_index=True)
else:
    result_df = pd.DataFrame(results)

# 排序
result_df = result_df.sort_values(by="date")

# 保存
result_df.to_csv(output_file, index=False, encoding="utf-8")

print("完成，总条数：", len(result_df))