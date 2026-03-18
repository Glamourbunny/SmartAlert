# -*- coding: utf-8 -*-
"""
飞书Webhook通知模块
"""
import json
import logging
import requests
from pathlib import Path


class FeishuNotifier:
    """飞书机器人通知器"""

    def __init__(self, webhook_url=None):
        """
        初始化飞书通知器

        Args:
            webhook_url: 飞书Webhook地址
        """
        if not webhook_url:
            # 从配置文件加载
            config = self._load_config()
            webhook_url = config.get("notification", {}).get("feishu_webhook", "")

        self.webhook_url = webhook_url
        self.enabled = bool(webhook_url)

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
        发送消息到飞书

        Args:
            message: 消息内容

        Returns:
            bool: 是否发送成功
        """
        if not self.enabled:
            logging.debug("飞书Webhook未配置，跳过通知")
            return False

        try:
            # 飞书卡片消息格式
            payload = {
                "msg_type": "interactive",
                "card": {
                    "header": {
                        "title": {
                            "tag": "plain_text",
                            "content": "📈 SmartAlert 理财提醒"
                        },
                        "template": "blue"
                    },
                    "elements": [
                        {
                            "tag": "markdown",
                            "content": message
                        }
                    ]
                }
            }

            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                data=json.dumps(payload),
                timeout=10
            )

            if response.status_code == 200:
                result = response.json()
                if result.get("code") == 0:
                    logging.info("飞书通知发送成功")
                    return True
                else:
                    logging.error(f"飞书通知失败: {result}")
            else:
                logging.error(f"飞书通知HTTP错误: {response.status_code}")

        except Exception as e:
            logging.error(f"飞书通知发送异常: {e}")

        return False

    def send_text(self, message):
        """发送纯文本消息"""
        if not self.enabled:
            return False

        try:
            payload = {
                "msg_type": "text",
                "content": {
                    "text": message
                }
            }

            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                data=json.dumps(payload),
                timeout=10
            )

            return response.status_code == 200

        except Exception as e:
            logging.error(f"飞书文本消息发送失败: {e}")
            return False
