import pandas as pd
import mplfinance as mpf
import os
import re


# 判断币种名称是否合法：只允许中文 + 英文 + 空格
def is_valid_name(text):
    if pd.isna(text):
        return False
    return bool(re.match(r'^[A-Za-z\u4e00-\u9fa5\s]+$', str(text)))


# 输入与输出文件路径
input_file = r"D:\python\kline_agents\data\kline\raw_data\weekly_kline_data_top_30.csv"
output_dir = r"D:\python\kline_agents\data\kline\raw_data\k_lines_monthly_top30"

# 创建输出文件夹
os.makedirs(output_dir, exist_ok=True)

# 读取数据（此处你的数据是周线数据）
df = pd.read_csv(input_file, encoding="utf-8-sig")

# 跳过名称非法的币种
df = df[df["gecko_name"].apply(is_valid_name)]

# 转换日期
df["start_date"] = pd.to_datetime(df["start_date"])
df["end_date"] = pd.to_datetime(df["end_date"])

# 遍历每个币种
for name, group in df.groupby("gecko_name"):

    # 排序
    group = group.sort_values("start_date")

    # 将 weekly 数据转换成 monthly K 线
    # 只使用 start_date 作为 K 线时间
    price_df = group[["start_date", "open", "high", "low", "close", "volume"]].copy()
    price_df = price_df.rename(columns={"start_date": "date"})
    price_df.index = pd.to_datetime(price_df["date"])
    price_df = price_df.drop(columns=["date"])

    # 按年月分组绘制
    monthly_groups = price_df.groupby([price_df.index.year, price_df.index.month])

    for (y, m), df_month in monthly_groups:

        if df_month.empty:
            continue

        clean_name = name.replace(" ", "_")
        save_name = f"{clean_name}_{y}_{m:02d}.png"
        save_path = os.path.join(output_dir, save_name)

        # 设置 K 线风格（与示例图一致）
        mc = mpf.make_marketcolors(
            up='green',
            down='red',
            wick='inherit',
            edge='inherit'
        )

        s = mpf.make_mpf_style(
            base_mpf_style='yahoo',
            marketcolors=mc,
            gridstyle='',
            facecolor='white'
        )

        try:
            mpf.plot(
                df_month,
                type="candle",
                volume=True,
                mav=(20,),               # 20日均线（你示例图带了一条黑色均线）
                style=s,
                title=f"{name} {y}-{m:02d} Monthly K-Line",
                figsize=(12, 6),
                tight_layout=True,
                savefig=save_path
            )
            print(f"已生成图像：{save_path}")

        except Exception as e:
            print(f"[错误] 无法绘制币种 {name} {y}-{m}: {e}")
