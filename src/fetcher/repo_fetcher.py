# -*- coding: utf-8 -*-
"""
国债逆回购收益获取模块
"""
import akshare as ak
import logging
from datetime import datetime, date


class RepoFetcher:
    """国债逆回购收益获取器"""

    def get_current_rate(self):
        """
        获取当前国债逆回购年化收益率(1天期)

        Returns:
            float: 年化收益率(百分比)
        """
        try:
            # 使用新版API获取国债逆回购数据
            df = ak.repo_rate_query()
            if df is not None and not df.empty:
                # 获取最新一天的数据
                latest = df.iloc[-1]
                # FR001 是1天期逆回购
                rate = float(latest["FR001"])
                logging.debug(f"国债逆回购1天期利率: {rate}%")
                return rate
        except Exception as e:
            logging.warning(f"获取国债逆回购数据失败: {e}")
            return self._get_rate_backup()

        return None

    def _get_rate_backup(self):
        """备用获取方式"""
        try:
            df = ak.repo_rate_query()
            if df is not None and not df.empty:
                return float(df.iloc[-1]["FR001"])
        except:
            return None

    def is_high_season(self):
        """
        判断当前是否为高收益时段(季末或年末)

        Returns:
            bool: 是否为高收益时段
        """
        today = date.today()
        month = today.month
        day = today.day

        # 季末判断：3、6、9、12月的最后一周
        if month in [3, 6, 9, 12]:
            # 月末最后一周
            if day >= 25:
                return True

        # 年末判断：12月最后两周
        if month == 12 and day >= 18:
            return True

        return False

    def get_all_rates(self):
        """
        获取所有期限的逆回购利率

        Returns:
            dict: 期限 -> 利率
        """
        try:
            df = ak.repo_rate_query()
            if df is not None and not df.empty:
                latest = df.iloc[-1]
                rates = {
                    "1天": float(latest["FR001"]),
                    "7天": float(latest["FR007"]),
                    "14天": float(latest["FR014"])
                }
                return rates
        except Exception as e:
            logging.error(f"获取全部逆回购利率失败: {e}")
            return {}
