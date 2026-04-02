import pandas as pd
from datetime import datetime

from environ.constant import FAMA_FRENCH_DAILY_FACTOR

# -----------------------------
# 1. 读取 CSV 文件
# -----------------------------
rf_all = pd.read_csv(
    FAMA_FRENCH_DAILY_FACTOR,
    skiprows=3,      # 跳过文件头
    skipfooter=3,    # 跳过文件尾说明
    engine="python"
)

# -----------------------------
# 2. 清理数据
# -----------------------------
# 重命名第一列为 'Date'
rf_all.rename(columns={rf_all.columns[0]: "Date"}, inplace=True)

# 将日期转换为 datetime 类型
rf_all["Date"] = pd.to_datetime(rf_all["Date"].astype(str), format="%Y%m%d")

# 设置日期为索引
rf_all.set_index("Date", inplace=True)

# 将其他列转换为 float
rf_all = rf_all.astype(float)

# -----------------------------
# 3. 筛选近 10 年
# -----------------------------
end_date = rf_all.index.max()
start_date = end_date.replace(year=end_date.year - 10)
rf_10y = rf_all.loc[start_date:end_date]

# -----------------------------
# 4. 保存为 CSV
# -----------------------------
rf_10y.to_csv("fama_french_daily_10y.csv")

print(f"保存成功：fama_french_daily_10y.csv，数据范围：{rf_10y.index.min().date()} - {rf_10y.index.max().date()}")