"""
Optimized script to fetch news from Cointelegraph
"""

import glob
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from tqdm import tqdm
from pathlib import Path

# 数据存储路径
DATA_PATH = Path(r"D:\python\kline_agents\data\news\news_data\news_titles") / "cointelegraph"
DATA_PATH.mkdir(parents=True, exist_ok=True)

# 启动 Chrome 浏览器
driver = webdriver.Chrome()


def save_results(results: list[dict[str, str]], date_str: str) -> None:
    """按日期保存抓取结果到 CSV"""
    if results:
        df_res = pd.DataFrame(results)
        df_res.to_csv(DATA_PATH / f"{date_str}.csv", index=False)

if __name__ == "__main__":
    # 获取已抓取的日期集合，查找速度 O(1)
    files = glob.glob(str(DATA_PATH / "*.csv"))
    scraped_dates = set(Path(file).stem for file in files)

    results = []
    current_date = None  # 当前正在处理的新闻日期

    # 遍历 sitemap 页
    for page in range(1, 22):
        driver.get(f"https://cointelegraph.com/sitemap/post-{page}.xml")
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # 提取新闻 URL 和时间戳
        urls = []
        timestamps = []
        for row in soup.find_all("tr")[1:]:
            url = row.find_all("td")[0].text
            timestamp = row.find_all("td")[6].text
            date_str = pd.to_datetime(timestamp).strftime("%Y-%m-%d")
            if date_str not in scraped_dates:
                urls.append(url)
                timestamps.append(timestamp)

        # 遍历每条新闻
        for url, timestamp in tqdm(zip(urls, timestamps), total=len(urls), desc=f"Fetching page {page}"):
            date_str = pd.to_datetime(timestamp).strftime("%Y-%m-%d")

            # 如果新闻日期变化，保存前一天的结果
            if current_date and date_str != current_date:
                save_results(results, current_date)
                results = []

            # 抓取新闻页面
            driver.get(url)
            soup = BeautifulSoup(driver.page_source, "html.parser")

            try:
                results.append({
                    "title": soup.find("title").text,
                    "url": url,
                    "update_timestamp": timestamp,
                    "create_timestamp": soup.find("time").attrs["datetime"],
                })
                current_date = date_str
            except:
                continue

    # 保存最后一批新闻
    save_results(results, current_date)
    driver.quit()
