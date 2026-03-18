# -*- coding: utf-8 -*-
"""
QQ通知模块 (基于Go-CQHTTP HTTP API)
"""
import json
import logging
import requests
from pathlib import Path


class QQNotifier:
    """QQ机器人通知器 (支持Go-CQHTTP)"""

    def __init__(self, http_api=None, group_id=None):
        """
        初始化QQ通知器

        Args:
            http_api: Go-CQHTTP HTTP API地址，如 http://localhost:5700
            group_id: 接收消息的群号
        """
        if not http_api or not group_id:
            config = self._load_config()
            http_api = config.get("notification", {}).get("qq_http_api", "")
            group_id = config.get("notification", {}).get("qq_group_id", "")

        self.http_api = http_api
        self.group_id = group_id
        self.enabled = bool(http_api and group_id)

    def _load_config(self):
        """加载配置"""
        config_path = Path(__file__).parent.parent / "config.json"
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}

    def send(self, message):
        """
        发送消息到QQ群

        Args:
            message: 消息内容

        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            logging.debug("QQ机器人未配置，跳过通知")
            return False

        try:
            # 发送群消息
            url = f"{self.http_api}/send_group_msg"
            payload = {
                "group_id": int(self.group_id),
                "message": message
            }

            response = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                data=json.dumps(payload),
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("status") == "ok":
                    logging.info("QQ通知发送成功")
                    return True
                else:
                    logging.error(f"QQ通知失败: {result}")
            else:
                logging.error(f"QQ通知HTTP错误: {response.status_code}")

        except Exception as e:
            logging.error(f"QQ通知发送异常: {e}")

        return False

    def send_text(self, message):
        """发送纯文本消息"""
        return self.send(message)

    def send_image(self, image_path):
        """
        发送图片到QQ群

        Args:
            image_path: 图片路径或URL

        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            return False

        try:
            url = f"{self.http_api}/send_group_msg"
            # CQ码格式发送图片
            message = f"[CQ:image,file={image_path}]"
            payload = {
                "group_id": int(self.group_id),
                "message": message
            }

            response = requests.post(
                url,
                headers={"Content-Type": "application/json"},
                data=json.dumps(payload),
                timeout=10
            )

            return response.status_code == 200

        except Exception as e:
            logging.error(f"QQ图片发送失败: {e}")
            return False
