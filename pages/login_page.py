# 登录页面对象类
import allure
from pages.base_page import BasePage
from common.logger import logger


class LoginPage(BasePage):
    """登录页面对象类"""

    # 登录弹窗相关元素 - 使用多种选择器增加容错性
    LOGIN_POPUP_BUTTON = "text=登录, a:has-text('登录'), button:has-text('登录'), [class*='login']"  # 登录按钮（可能打开弹窗或跳转页面）
    LOGIN_POPUP_MODAL = ".ant-modal-content, .modal-content, [class*='modal']"  # 登录弹窗内容区
    LOGIN_POPUP_USERNAME = "#username, input[name='username'], input[placeholder*='用户'], input[id='username']"  # 弹窗中的用户名输入框
    LOGIN_POPUP_PASSWORD = "#password, input[name='password'], input[type='password'], input[id='password']"  # 弹窗中的密码输入框
    LOGIN_POPUP_SUBMIT = ".ant-modal-content button[type='submit'], .modal-content button[type='submit'], button:has-text('登 录'), button:has-text('登录')"  # 弹窗中的登录提交按钮

    # 登录页面相关元素（独立页面）
    LOGIN_PAGE_USERNAME = "input[name='username'], input[id='username'], input[placeholder*='用户'], input[type='text']"  # 用户名输入框
    LOGIN_PAGE_PASSWORD = "input[name='password'], input[id='password'], input[type='password']"  # 密码输入框
    LOGIN_PAGE_SUBMIT = "button[type='submit'], button:has-text('登 录'), button:has-text('登录'), input[type='submit']"  # 登录按钮

    # 错误提示相关元素
    ERROR_MESSAGE = "[class*='error'], .ant-form-item-explain-error, .el-form-item__error, [class*='message-error'], .error"  # 错误提示
    PASSWORD_ERROR_TIP = "text=你已经输错密码, text=密码错误"  # 密码错误提示

    # 登录成功后相关元素
    USER_NICKNAME = "[class*='user-name'], [class*='nickname'], [class*='userInfo'], .username, .user-info, [class*='avatar']"  # 用户昵称显示

    def __init__(self, page):
        super().__init__(page)
        self.base_url = "https://testforgeplus.trustie.net"

    @allure.step("打开登录弹窗")
    def open_login_popup(self) -> None:
        """打开登录弹窗"""
        logger.info("点击登录按钮打开弹窗")
        # 尝试多种方式点击登录按钮
        self._click_login_button()
        # 等待弹窗出现
        self.wait_for_element(self.LOGIN_POPUP_MODAL, state="visible")
        logger.info("登录弹窗已打开")

    def _click_login_button(self) -> None:
        """尝试多种方式点击登录按钮"""
        # 方法1: 尝试文本匹配
        try:
            self.page.click("text=登录", timeout=5000)
            logger.info("通过text=登录找到并点击")
            return
        except:
            pass

        # 方法2: 尝试链接
        try:
            self.page.click("a:has-text('登录')", timeout=5000)
            logger.info("通过a:has-text('登录')找到并点击")
            return
        except:
            pass

        # 方法3: 尝试按钮
        try:
            self.page.click("button:has-text('登录')", timeout=5000)
            logger.info("通过button:has-text('登录')找到并点击")
            return
        except:
            pass

        # 方法4: 尝试类名
        try:
            self.page.click("[class*='login']", timeout=5000)
            logger.info("通过[class*='login']找到并点击")
            return
        except:
            pass

        # 方法5: 尝试 XPath
        try:
            self.page.click("//*[contains(text(),'登录')]", timeout=5000)
            logger.info("通过XPath找到并点击")
            return
        except Exception as e:
            logger.error(f"所有点击登录按钮的方法都失败: {str(e)}")
            raise

    @allure.step("在弹窗中输入用户名和密码并登录")
    def login_via_popup(self, username: str, password: str) -> None:
        """
        通过弹窗登录

        Args:
            username: 用户名
            password: 密码
        """
        # 输入用户名
        self.fill(self.LOGIN_POPUP_USERNAME, username, "弹窗用户名输入框")
        # 输入密码
        self.fill(self.LOGIN_POPUP_PASSWORD, password, "弹窗密码输入框")
        # 点击登录按钮
        self.click(self.LOGIN_POPUP_SUBMIT, "弹窗登录按钮")

    @allure.step("打开登录页面")
    def open_login_page(self) -> None:
        """打开登录页面"""
        login_url = f"{self.base_url}/login"
        logger.info(f"打开登录页面: {login_url}")
        self.goto(login_url)

    @allure.step("在登录页面输入用户名和密码并登录")
    def login_via_page(self, username: str, password: str) -> None:
        """
        通过登录页面登录

        Args:
            username: 用户名
            password: 密码
        """
        # 输入用户名
        self.fill(self.LOGIN_PAGE_USERNAME, username, "登录页面用户名输入框")
        # 输入密码
        self.fill(self.LOGIN_PAGE_PASSWORD, password, "登录页面密码输入框")
        # 点击登录按钮
        self.click(self.LOGIN_PAGE_SUBMIT, "登录页面登录按钮")

    @allure.step("获取密码错误提示信息")
    def get_password_error_message(self) -> str:
        """
        获取密码错误提示信息

        Returns:
            错误提示文本
        """
        # 等待错误提示出现
        self.wait_for_element(self.ERROR_MESSAGE, state="visible", timeout=10000)
        text = self.get_text(self.ERROR_MESSAGE, "密码错误提示")
        logger.info(f"获取到密码错误提示: {text}")
        return text

    @allure.step("检查是否还有密码错误提示")
    def has_password_error_tip(self) -> bool:
        """
        检查是否还有密码错误提示

        Returns:
            是否存在错误提示
        """
        return self.is_visible(self.PASSWORD_ERROR_TIP, timeout=5000)

    @allure.step("获取用户昵称")
    def get_logged_in_nickname(self) -> str:
        """
        获取登录后的用户昵称

        Returns:
            用户昵称
        """
        # 等待用户信息加载
        self.wait_for_element(self.USER_NICKNAME, state="visible", timeout=15000)
        nickname = self.get_text(self.USER_NICKNAME, "用户昵称")
        logger.info(f"获取到用户昵称: {nickname}")
        return nickname

    @allure.step("检查是否登录成功（弹窗关闭）")
    def is_popup_closed(self) -> bool:
        """
        检查登录弹窗是否已关闭

        Returns:
            弹窗是否关闭
        """
        # 等待一段时间让弹窗关闭
        self.page.wait_for_timeout(2000)
        is_closed = not self.is_visible(self.LOGIN_POPUP_MODAL, timeout=3000)
        logger.info(f"弹窗关闭状态: {is_closed}")
        return is_closed
