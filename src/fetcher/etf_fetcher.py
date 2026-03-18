# -*- coding: utf-8 -*-
"""
ETF价格获取模块
"""
import requests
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
        self.base_url = "https://push2.eastmoney.com/api/qt/ulist.np/get"

    def get_price(self, etf_code):
        """
        获取ETF实时价格

        Args:
            etf_code: ETF代码，如 510300

        Returns:
            float: 当前价格，失败返回None
        """
        try:
            # 判断市场：1=上海，0=深圳
            if etf_code.startswith("5") or etf_code.startswith("1"):
                market = "1"  # 上海
            else:
                market = "0"  # 深圳

            params = {
                "fltt": 2,
                "invt": 2,
                "fields": "f1,f2,f3,f4,f12,f13,f14",
                "secids": f"{market}.{etf_code}",
            }

            response = requests.get(self.base_url, params=params, timeout=10)
            data = response.json()

            if data.get("data") and data["data"].get("diff"):
                price = float(data["data"]["diff"][0]["f2"])
                logging.debug(f"ETF {etf_code} 最新价格: {price}")
                return price

        except Exception as e:
            logging.error(f"获取ETF {etf_code} 失败: {e}")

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
