import pandas as pd
import re

# 判断是否为有效币种（仅中文、英文）
def is_valid_name(text):
    if pd.isna(text):
        return False
    # 只允许中文 + 英文 + 空格
    return bool(re.match(r'^[A-Za-z\u4e00-\u9fa5\s]+$', str(text)))

def process_weekly_kline(input_file, output_file):
    # 读取 CSV
    df = pd.read_csv(input_file, encoding="utf-8-sig")

    # 转换日期格式
    df["date"] = pd.to_datetime(df["date"])

    # 如果币种名称有问题，过滤掉
    df = df[df["gecko_name"].apply(is_valid_name)]

    # 仍然按 gecko_name 分类
    all_results = []

    for name, group in df.groupby("gecko_name"):
        group = group.sort_values("date")

        # 重新定义“周的起点”为该币种自身的第一天
        group["week_index"] = ((group["date"] - group["date"].iloc[0]).dt.days // 7)

        # 按周聚合
        weekly = group.groupby("week_index").agg(
            start_date=("date", "first"),
            end_date=("date", "last"),
            open=("prices", "first"),
            close=("prices", "last"),
            high=("prices", "max"),
            low=("prices", "min"),
            volume=("total_volumes", "sum")  # 累加每周交易量
        ).reset_index(drop=True)

        # 添加币种名称
        weekly["gecko_name"] = name

        all_results.append(weekly)

    # 合并所有币种
    final = pd.concat(all_results, ignore_index=True)

    # 保存
    final.to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"已保存到：{output_file}")

# ------------------------
# 调用示例
# ------------------------
process_weekly_kline(
    input_file=r"D:\python\kline_agents\data\kline\raw_data\coingecko_charts.csv",
    output_file=r"D:\python\kline_agents\data\kline\raw_data\weekly_kline_data_all.csv"
)
