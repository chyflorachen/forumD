# 钉钉通知模块
import json
import time
import hmac
import hashlib
import base64
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional
import requests
from config.setting import config
from common.logger import logger


class DingTalkNotifier:
    """钉钉通知处理器"""

    def __init__(self):
        self.is_enable = config.get('dingtalk.is_enable', False)
        self.token = config.get('dingtalk.token', '')
        self.secret = config.get('dingtalk.secret', '')
        self.at_mobiles = config.get('dingtalk.at_mobiles', [])

    def _get_sign(self) -> str:
        """
        生成签名

        Returns:
            签名字符串
        """
        if not self.secret:
            return ""

        timestamp = str(round(time.time() * 1000))
        secret_enc = self.secret.encode('utf-8')
        string_to_sign = '{}\n{}'.format(timestamp, self.secret)
        string_to_sign_enc = string_to_sign.encode('utf-8')
        hmac_code = hmac.new(secret_enc, string_to_sign_enc, digestmod=hashlib.sha256).digest()
        sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
        return timestamp, sign

    def _send_request(self, webhook: str, data: dict) -> bool:
        """
        发送请求到钉钉

        Args:
            webhook: Webhook地址
            data: 请求数据

        Returns:
            是否发送成功
        """
        try:
            headers = {'Content-Type': 'application/json'}
            response = requests.post(webhook, headers=headers, data=json.dumps(data), timeout=10)
            result = response.json()

            if result.get('errcode') == 0:
                logger.info("钉钉消息发送成功")
                return True
            else:
                logger.error(f"钉钉消息发送失败: {result.get('errmsg')}")
                return False
        except Exception as e:
            logger.error(f"钉钉消息发送异常: {str(e)}")
            return False

    def send_test_result(
        self,
        total: int,
        passed: int,
        failed: int,
        skipped: int = 0,
        duration: float = 0,
        report_url: str = ""
    ) -> bool:
        """
        发送测试结果通知

        Args:
            total: 总用例数
            passed: 通过数
            failed: 失败数
            skipped: 跳过数
            duration: 测试耗时（秒）
            report_url: Allure报告链接

        Returns:
            是否发送成功
        """
        if not self.is_enable:
            logger.info("钉钉通知未启用，跳过发送")
            return False

        if not self.token:
            logger.warning("钉钉token未配置，跳过发送")
            return False

        # 构建Webhook URL
        timestamp, sign = self._get_sign()
        webhook = f"https://oapi.dingtalk.com/robot/send?access_token={self.token}"
        if sign:
            webhook += f"&timestamp={timestamp}&sign={sign}"

        # 构建消息内容
        status_emoji = "✅" if failed == 0 else "❌"
        status_text = "通过" if failed == 0 else "失败"

        # 构建At信息
        at_mobiles = self.at_mobiles if self.at_mobiles else []

        # Markdown格式消息
        markdown_content = {
            "msgtype": "markdown",
            "markdown": {
                "title": f"UI自动化测试报告 - {status_text}",
                "text": f"## 🧪 UI自动化测试报告\n\n"
                        f"**状态**: {status_emoji} {status_text}\n\n"
                        f"**测试时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                        f"**测试结果**:\n"
                        f"- 📊 总计: {total} 个用例\n"
                        f"- ✅ 通过: {passed} 个\n"
                        f"- ❌ 失败: {failed} 个\n"
                        f"- ⏭️ 跳过: {skipped} 个\n"
                        f"- ⏱️ 耗时: {duration:.2f} 秒\n\n"
                        f"{f'**报告链接**: [点击查看]({report_url})' if report_url else ''}\n\n"
                        f"> 测试由 MiniMax Agent 自动执行"
            },
            "at": {
                "atMobiles": at_mobiles,
                "isAtAll": False
            }
        }

        logger.info(f"开始发送钉钉通知: 总计{total}个用例，通过{passed}个，失败{failed}个")
        return self._send_request(webhook, markdown_content)


# 全局钉钉通知实例
dingtalk_notifier = DingTalkNotifier()
