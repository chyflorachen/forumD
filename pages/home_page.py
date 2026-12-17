# 首页/个人中心页面对象类
import allure
from pages.base_page import BasePage
from common.logger import logger


class HomePage(BasePage):
    """首页/个人中心页面对象类"""

    # 用户信息相关元素
    USER_NICKNAME = ".user-info, .ant-dropdown-trigger, [class*='user-name'], [class*='nickname'], .username"  # 用户昵称
    USER_AVATAR = ".user-avatar, [class*='avatar']"  # 用户头像
    USER_DROPDOWN = ".ant-dropdown-link, [class*='dropdown']"  # 用户下拉菜单

    # 导航相关元素
    EXPLORE_MENU = "a[href*='explore'], text=探索"  # 探索菜单
    PROJECTS_MENU = "a[href*='projects'], text=项目"  # 项目菜单

    def __init__(self, page):
        super().__init__(page)
        self.base_url = "https://testforgeplus.trustie.net"

    @allure.step("打开首页")
    def open_homepage(self) -> None:
        """打开首页"""
        homepage_url = f"{self.base_url}/explore"
        logger.info(f"打开首页: {homepage_url}")
        self.goto(homepage_url)

    @allure.step("获取用户昵称")
    def get_nickname(self) -> str:
        """
        获取当前登录用户的昵称

        Returns:
            用户昵称
        """
        # 等待用户信息加载
        self.wait_for_element(self.USER_NICKNAME, state="visible", timeout=15000)
        nickname = self.get_text(self.USER_NICKNAME, "用户昵称")
        logger.info(f"当前登录用户昵称: {nickname}")
        return nickname

    @allure.step("检查用户是否已登录")
    def is_logged_in(self) -> bool:
        """
        检查用户是否已登录

        Returns:
            是否已登录
        """
        return self.is_visible(self.USER_NICKNAME, timeout=5000)

    @allure.step("获取当前页面URL")
    def get_current_url(self) -> str:
        """
        获取当前页面URL

        Returns:
            当前URL
        """
        url = self.page.url
        logger.info(f"当前页面URL: {url}")
        return url

    @allure.step("检查URL是否包含指定路径")
    def url_contains(self, path: str) -> bool:
        """
        检查当前URL是否包含指定路径

        Args:
            path: 路径片段

        Returns:
            是否包含
        """
        result = path in self.page.url
        logger.info(f"URL包含'{path}': {result}")
        return result
