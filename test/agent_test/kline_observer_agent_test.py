import json
from agent.kline_observer_agent import KLineObserverAgent


def main():
    # 1. 初始化 agent
    agent = KLineObserverAgent(
        model="gpt-4o-2024-08-06"   # 可换成你当前可用模型
    )

    # 2. 测试图片路径（本地或URL）
    image_path = r"https://media.githubusercontent.com/media/cherryY991/kline/master/k_lines_daily_top30/ASTERUSDT-2025-10.png"
    # 也可以用URL:
    # image_path = "https://xxx.com/kline.png"

    # 3. 调用分析函数
    result = agent.analyze_kline(image_path)

    # 4. 打印结果
    print("\n===== RAW RESULT =====")
    print(result)

    # 5. 美化输出（如果是合法JSON）
    if isinstance(result, dict):
        print("\n===== FORMATTED JSON =====")
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()