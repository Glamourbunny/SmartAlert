# -*- coding: utf-8 -*-
"""
可转债打新数据获取模块
"""
import akshare as ak
import logging
from datetime import datetime, timedelta


class CBFetcher:
    """可转债打新数据获取器"""

    def get_upcoming_bonds(self, days=7):
        """
        获取即将发行的可转债列表

        注意：由于akshare API限制，此功能暂时返回已有可转债信息
        实际打新提醒建议通过券商APP设置

        Args:
            days: 查询未来多少天，默认为7天

        Returns:
            list: 可转债信息列表
        """
        try:
            # 获取可转债列表
            df = ak.bond_cb_jsl()
            if df is None or df.empty:
                return []

            bonds = []
            # 返回部分可转债信息作为展示
            for _, row in df.head(10).iterrows():
                bonds.append({
                    "name": row.get("转债名称", "未知"),
                    "code": row.get("代码", ""),
                    "price": row.get("现价", ""),
                    "date": "可查询"
                })

            return bonds

        except Exception as e:
            logging.error(f"获取可转债数据失败: {e}")
            return []

    def get_recent_bonds(self, limit=10):
        """
        获取近期可转债

        Args:
            limit: 返回数量限制

        Returns:
            list: 可转债列表
        """
        try:
            df = ak.bond_cb_jsl()
            if df is None or df.empty:
                return []

            recent = df.head(limit)
            bonds = []
            for _, row in recent.iterrows():
                bonds.append({
                    "name": row.get("转债名称", "未知"),
                    "code": row.get("代码", ""),
                    "price": row.get("现价", "")
                })
            return bonds

        except Exception as e:
            logging.error(f"获取近期可转债失败: {e}")
            return []

    def get_bond_info(self, code):
        """
        获取指定可转债详情

        Args:
            code: 可转债代码

        Returns:
            dict: 可转债信息
        """
        try:
            df = ak.bond_cb_jsl()
            if df is None or df.empty:
                return {}

            bond = df[df["代码"] == code]
            if not bond.empty:
                row = bond.iloc[0]
                return {
                    "name": row.get("转债名称", ""),
                    "code": row.get("代码", ""),
                    "price": row.get("现价", ""),
                    "change": row.get("涨跌幅", ""),
                    "turnover": row.get("成交额", "")
                }
        except Exception as e:
            logging.error(f"获取可转债{code}详情失败: {e}")

        return {}
