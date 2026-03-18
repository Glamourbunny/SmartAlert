# -*- coding: utf-8 -*-
"""
SmartAlert - 理财提醒主程序
帮助用户发现低风险套利机会
"""
import json
import logging
import time
from datetime import datetime
from pathlib import Path
import sys

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from notifier import FeishuNotifier, QQNotifier
from fetcher import ETFFetcher, RepoFetcher, CBFetcher
from scheduler import Scheduler


def load_config():
    """加载配置文件"""
    config_path = Path(__file__).parent / "config.json"
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)


def setup_logging():
    """配置日志"""
    log_dir = Path(__file__).parent / "logs"
    log_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_dir / f"smartalert_{datetime.now().strftime('%Y%m%d')}.log", encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


def check_etf_price(config, notifiers):
    """检查ETF价格"""
    fetcher = ETFFetcher()
    etf_config = config.get("etf", {})
    watch_list = etf_config.get("watch_list", [])
    price_alerts = etf_config.get("price_alerts", {})

    for code in watch_list:
        try:
            price = fetcher.get_price(code)
            alerts = price_alerts.get(code, {})

            msg = f"📊 ETF {code} 当前价格: {price}"
            high = alerts.get("high")
            low = alerts.get("low")

            if high and price >= high:
                msg += f"\n⚠️ 达到高阈值 {high}！"
            if low and price <= low:
                msg += f"\n⚠️ 达到低阈值 {low}！"

            logging.info(msg)
            for notifier in notifiers:
                notifier.send(msg)
        except Exception as e:
            logging.error(f"获取ETF {code} 失败: {e}")


def check_repo_rate(config, notifiers):
    """检查国债逆回购收益"""
    fetcher = RepoFetcher()
    repo_config = config.get("repo", {})
    min_rate = repo_config.get("min_rate", 3.0)

    try:
        rate = fetcher.get_current_rate()
        is_high_season = fetcher.is_high_season()

        msg = f"💰 国债逆回购(1天)年化收益率: {rate}%"
        if is_high_season:
            msg += " 📅 当前为高收益时段(季末/年终)"
        if rate >= min_rate:
            msg += f"\n⚠️ 收益率超过{min_rate}%阈值！"

        logging.info(msg)
        for notifier in notifiers:
            notifier.send(msg)
    except Exception as e:
        logging.error(f"获取国债逆回购数据失败: {e}")


def check_cb_new(config, notifiers):
    """检查可转债打新"""
    fetcher = CBFetcher()
    cb_config = config.get("cb", {})
    remind_days = cb_config.get("remind_days_before", 3)

    try:
        new_bonds = fetcher.get_upcoming_bonds()
        if new_bonds:
            msg = f"📝 即将发行的可转债 ({len(new_bonds)}只):\n"
            for bond in new_bonds[:5]:
                msg += f"  - {bond['name']}: 发行日 {bond['date']}\n"
            logging.info(msg)
            for notifier in notifiers:
                notifier.send(msg)
        else:
            logging.info("近期无可转债发行")


def main():
    """主函数"""
    # 加载配置
    config = load_config()

    # 初始化通知器
    notifiers = []
    feishu = FeishuNotifier()
    if feishu.enabled:
        notifiers.append(feishu)

    qq = QQNotifier()
    if qq.enabled:
        notifiers.append(qq)

    # 初始化调度器
    scheduler = Scheduler()

    # 添加定时任务
    etf_interval = config.get("check_interval", {}).get("etf", 60)
    repo_interval = config.get("check_interval", {}).get("repo", 300)
    cb_interval = config.get("check_interval", {}).get("cb", 3600)

    scheduler.add_interval_task(
        lambda: check_etf_price(config, notifiers),
        etf_interval,
        "check_etf"
    )
    scheduler.add_interval_task(
        lambda: check_repo_rate(config, notifiers),
        repo_interval,
        "check_repo"
    )
    scheduler.add_interval_task(
        lambda: check_cb_new(config, notifiers),
        cb_interval,
        "check_cb"
    )

    # 启动调度器
    scheduler.start()


if __name__ == "__main__":
    setup_logging()
    main()
