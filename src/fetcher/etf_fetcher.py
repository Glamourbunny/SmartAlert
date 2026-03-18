# -*- coding: utf-8 -*-
"""
ETF价格获取模块
"""
import akshare as ak
import logging


class ETFFetcher:
    """ETF价格获取器"""

    def __init__(self):
        self.etf_name_map = {
            "510300": "沪深300ETF",
            "159915": "创业板ETF",
            "512880": "证券ETF",
            "512690": "消费ETF",
            "159995": "券商ETF"
        }

    def get_price(self, etf_code):
        """
        获取ETF实时价格

        Args:
            etf_code: ETF代码，如 510300

        Returns:
            float: 当前价格，失败返回None
        """
        try:
            # 使用akshare获取ETF实时行情
            df = ak.fund_etf_hist_em(symbol=etf_code, period="daily", start_date="20240101", adjust="qfq")
            if df is not None and not df.empty:
                latest = df.iloc[-1]
                price = float(latest["收盘"])
                logging.debug(f"ETF {etf_code} 最新价格: {price}")
                return price
        except Exception as e:
            logging.warning(f"使用akshare获取{etf_code}失败，尝试备用方法: {e}")
            return self._get_price_backup(etf_code)

        return None

    def _get_price_backup(self, etf_code):
        """备用获取方式"""
        try:
            # 尝试使用东方财富ETF现货行情
            df = ak.fund_etf_spot_em()
            if df is not None:
                etf_info = df[df["代码"] == etf_code]
                if not etf_info.empty:
                    return float(etf_info.iloc[0]["最新价"])
        except Exception as e:
            logging.error(f"备用方法获取{etf_code}也失败: {e}")
        return None

    def get_name(self, etf_code):
        """获取ETF名称"""
        return self.etf_name_map.get(etf_code, f"ETF{etf_code}")

    def get_realtime_quotes(self, etf_codes):
        """批量获取实时报价"""
        results = {}
        for code in etf_codes:
            price = self.get_price(code)
            if price:
                results[code] = {
                    "name": self.get_name(code),
                    "price": price
                }
        return results
