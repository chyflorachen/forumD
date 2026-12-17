# 基础页面对象类
import time
import allure
from pathlib import Path
from typing import Optional, Tuple, List
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from config.setting import config
from common.logger import logger
from common.utils import get_project_root, sanitize_filename


def try_selectors(page: Page, selectors: str, action: str = "wait", timeout: int = 30000):
    """
    尝试多个选择器，执行指定操作

    Args:
        page: Playwright Page对象
        selectors: 逗号分隔的选择器字符串
        action: 操作类型 (wait, click, fill, text, is_visible)
        timeout: 超时时间（毫秒）

    Returns:
        操作结果或元素

    Raises:
        Exception: 所有选择器都失败时
    """
    # 解析选择器列表
    selector_list = [s.strip() for s in selectors.split(",")]

    last_error = None
    for selector in selector_list:
        try:
            if action == "wait":
                page.wait_for_selector(selector, state="visible", timeout=timeout)
                return True
            elif action == "click":
                page.click(selector, timeout=timeout)
                return True
            elif action == "fill":
                return selector  # 返回找到的选择器
            elif action == "text":
                return page.text_content(selector)
            elif action == "is_visible":
                page.wait_for_selector(selector, state="visible", timeout=timeout)
                return True
        except Exception as e:
            last_error = e
            continue

    # 所有选择器都失败
    raise Exception(f"所有选择器都失败 ({selectors}): {last_error}")


class BasePage:
    """基础页面对象类，封装Playwright常用操作"""

    def __init__(self, page: Page):
        """
        初始化基础页面对象

        Args:
            page: Playwright Page对象
        """
        self.page = page
        self.timeout = config.get('env.timeout', 30000)  # 毫秒
        self.wait_timeout = config.get('env.wait_element_timeout', 10)  # 秒

    def goto(self, url: str, wait_until: str = "networkidle") -> None:
        """
        访问URL

        Args:
            url: 目标URL
            wait_until: 等待策略
        """
        with allure.step(f"打开URL: {url}"):
            try:
                logger.info(f"正在访问: {url}")
                self.page.goto(url, wait_until=wait_until, timeout=self.timeout)
                logger.info(f"访问成功: {url}")
            except Exception as e:
                logger.error(f"访问失败: {url}, 错误: {str(e)}")
                self.take_screenshot("goto_failed")
                raise

    def click(self, selector: str, desc: str = "", timeout: Optional[int] = None) -> None:
        """
        点击元素

        Args:
            selector: 元素选择器（支持逗号分隔的多个备选选择器）
            desc: 元素描述
            timeout: 超时时间（毫秒）
        """
        with allure.step(f"点击: {desc or selector}"):
            try:
                wait_time = timeout or self.timeout
                # 尝试等待元素出现
                try_selectors(self.page, selector, action="wait", timeout=wait_time)
                # 尝试点击元素
                try_selectors(self.page, selector, action="click", timeout=wait_time)
                logger.info(f"点击成功: {desc or selector}")
                # 等待一小段时间，兼容网络慢的情况
                self.page.wait_for_load_state("networkidle", timeout=self.timeout)
            except PlaywrightTimeoutError:
                logger.error(f"点击超时: {desc or selector}")
                self.take_screenshot(f"click_timeout_{sanitize_filename(selector)}")
                raise
            except Exception as e:
                logger.error(f"点击失败: {desc or selector}, 错误: {str(e)}")
                self.take_screenshot(f"click_failed_{sanitize_filename(selector)}")
                raise

    def fill(self, selector: str, value: str, desc: str = "", clear: bool = True) -> None:
        """
        输入文本

        Args:
            selector: 元素选择器（支持逗号分隔的多个备选选择器）
            value: 输入的值
            desc: 元素描述
            clear: 是否先清空输入框
        """
        with allure.step(f"输入: {desc or selector} -> {value}"):
            try:
                # 尝试找到有效的选择器
                valid_selector = try_selectors(self.page, selector, action="fill", timeout=self.timeout)
                if clear:
                    self.page.fill(valid_selector, "")  # 先清空
                self.page.fill(valid_selector, value)
                logger.info(f"输入成功: {desc or selector} = {value}")
            except Exception as e:
                logger.error(f"输入失败: {desc or selector}, 错误: {str(e)}")
                self.take_screenshot(f"fill_failed_{sanitize_filename(selector)}")
                raise

    def get_text(self, selector: str, desc: str = "") -> str:
        """
        获取元素文本

        Args:
            selector: 元素选择器（支持逗号分隔的多个备选选择器）
            desc: 元素描述

        Returns:
            元素文本内容
        """
        with allure.step(f"获取文本: {desc or selector}"):
            try:
                # 尝试获取文本
                text = try_selectors(self.page, selector, action="text", timeout=self.timeout)
                logger.info(f"获取文本成功: {desc or selector} = {text}")
                return text or ""
            except Exception as e:
                logger.error(f"获取文本失败: {desc or selector}, 错误: {str(e)}")
                self.take_screenshot(f"get_text_failed_{sanitize_filename(selector)}")
                raise

    def get_attribute(self, selector: str, attribute: str, desc: str = "") -> Optional[str]:
        """
        获取元素属性

        Args:
            selector: 元素选择器
            attribute: 属性名
            desc: 元素描述

        Returns:
            属性值
        """
        with allure.step(f"获取属性: {desc or selector} -> {attribute}"):
            try:
                self.page.wait_for_selector(selector, state="visible", timeout=self.timeout)
                value = self.page.get_attribute(selector, attribute)
                logger.info(f"获取属性成功: {desc or selector} {attribute} = {value}")
                return value
            except Exception as e:
                logger.error(f"获取属性失败: {desc or selector} {attribute}, 错误: {str(e)}")
                raise

    def is_visible(self, selector: str, timeout: int = 5000) -> bool:
        """
        检查元素是否可见

        Args:
            selector: 元素选择器（支持逗号分隔的多个备选选择器）
            timeout: 超时时间（毫秒）

        Returns:
            是否可见
        """
        try:
            try_selectors(self.page, selector, action="is_visible", timeout=timeout)
            return True
        except:
            return False

    def wait_for_element(self, selector: str, state: str = "visible", timeout: Optional[int] = None) -> bool:
        """
        等待元素

        Args:
            selector: 元素选择器（支持逗号分隔的多个备选选择器）
            state: 等待状态（visible, hidden, attached）
            timeout: 超时时间（毫秒）

        Returns:
            是否成功
        """
        wait_time = timeout or self.timeout
        try:
            # 注意：wait_for_selector 不支持逗号分隔的选择器，需要特殊处理
            selector_list = [s.strip() for s in selector.split(",")]
            for sel in selector_list:
                try:
                    self.page.wait_for_selector(sel, state=state, timeout=wait_time)
                    logger.info(f"元素等待成功: {sel} ({state})")
                    return True
                except:
                    continue
            logger.warning(f"元素等待超时: {selector} ({state})")
            return False
        except PlaywrightTimeoutError:
            logger.warning(f"元素等待超时: {selector} ({state})")
            return False

    def wait_for_url(self, url: str, timeout: Optional[int] = None) -> bool:
        """
        等待URL变化

        Args:
            url: 期望的URL（可以是部分匹配）
            timeout: 超时时间（毫秒）

        Returns:
            是否成功
        """
        wait_time = timeout or self.timeout
        try:
            self.page.wait_for_url(url, timeout=wait_time)
            logger.info(f"URL等待成功: {url}")
            return True
        except PlaywrightTimeoutError:
            logger.warning(f"URL等待超时: {url}")
            return False

    def get_current_url(self) -> str:
        """
        获取当前页面URL

        Returns:
            当前URL
        """
        return self.page.url

    def take_screenshot(self, name: str = "screenshot") -> str:
        """
        截图

        Args:
            name: 截图文件名

        Returns:
            截图文件路径
        """
        try:
            screenshot_dir = get_project_root() / "logs" / "screenshots"
            screenshot_dir.mkdir(parents=True, exist_ok=True)

            filename = f"{sanitize_filename(name)}_{int(time.time())}.png"
            filepath = screenshot_dir / filename

            self.page.screenshot(path=str(filepath), full_page=True)
            logger.info(f"截图成功: {filepath}")

            # 将截图添加到Allure报告
            with open(filepath, 'rb') as f:
                allure.attach(
                    f.read(),
                    name=name,
                    attachment_type=allure.attachment_type.PNG
                )

            return str(filepath)
        except Exception as e:
            logger.error(f"截图失败: {str(e)}")
            return ""

    def reload(self) -> None:
        """
        刷新页面
        """
        with allure.step("刷新页面"):
            try:
                self.page.reload(wait_until="networkidle", timeout=self.timeout)
                logger.info("页面刷新成功")
            except Exception as e:
                logger.error(f"页面刷新失败: {str(e)}")
                raise
