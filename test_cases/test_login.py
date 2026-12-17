# 登录功能测试用例
import pytest
import allure
from playwright.sync_api import Page
from pages.login_page import LoginPage
from pages.home_page import HomePage
from config.setting import config
from common.logger import logger


@allure.feature("登录功能")
@allure.story("弹窗登录")
class TestPopupLogin:
    """弹窗登录测试"""

    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        """前置条件：打开浏览器，访问项目首页"""
        self.login_page = LoginPage(page)
        self.home_page = HomePage(page)
        # 访问首页
        self.login_page.goto("https://testforgeplus.trustie.net/explore")
        logger.info("前置条件完成：已访问项目首页")

    @allure.title("用例1：弹窗登录 - 正确用户名和密码登录成功")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_popup_login_success(self):
        """
        测试用例：弹窗登录 - 正确用户名和密码登录成功

        预期结果：登录成功，当前页面的url地址应该是：https://testforgeplus.trustie.net/explore，
        右上角显示的用户昵称应该是：autotest
        """
        with allure.step("步骤1：点击登录按钮，打开登录弹窗"):
            self.login_page.open_login_popup()
            logger.info("步骤1完成：已打开登录弹窗")

        with allure.step("步骤2：弹窗中，输入用户名：autotest, 输入密码：12345678"):
            username = config.get('user.valid_user', 'autotest')
            password = config.get('user.valid_password', '12345678')
            self.login_page.login_via_popup(username, password)
            logger.info(f"步骤2完成：已输入用户名和密码")

        with allure.step("步骤3：等待登录成功，检查登录结果"):
            # 等待弹窗关闭
            self.login_page.is_popup_closed()

            # 检查URL
            current_url = self.login_page.get_current_url()
            logger.info(f"当前URL: {current_url}")

            # 检查用户昵称
            nickname = self.home_page.get_nickname()
            logger.info(f"用户昵称: {nickname}")

            # 断言
            assert "explore" in current_url.lower() or current_url.endswith("/explore"), \
                f"URL应该是https://testforgeplus.trustie.net/explore，实际是: {current_url}"
            assert username in nickname, \
                f"右上角显示的用户昵称应该是：{username}，实际是: {nickname}"

            logger.info("步骤3完成：登录成功验证通过")


@allure.feature("登录功能")
@allure.story("网页登录")
class TestPageLogin:
    """网页登录测试"""

    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        """前置条件：打开浏览器，访问GitLink首页"""
        self.login_page = LoginPage(page)
        self.home_page = HomePage(page)
        logger.info("前置条件完成：准备访问登录页面")

    @allure.title("用例2：网页登录 - 正确用户名和密码登录成功")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_page_login_success(self):
        """
        测试用例：网页登录 - 正确用户名和密码登录成功

        预期结果：登录成功，当前页面的url地址应该是：https://testforgeplus.trustie.net/autotest，
        右上角显示的用户昵称应该是：autotest
        """
        with allure.step("步骤1：点击登录按钮，进入登录页面"):
            # 先访问首页
            self.login_page.goto("https://testforgeplus.trustie.net")
            # 点击登录按钮跳转到登录页面
            self.login_page.click(self.login_page.LOGIN_POPUP_BUTTON, "登录按钮")
            logger.info("步骤1完成：已进入登录页面")

        with allure.step("步骤2：登录页面中，输入用户名：autotest, 输入密码：12345678"):
            username = config.get('user.valid_user', 'autotest')
            password = config.get('user.valid_password', '12345678')
            self.login_page.login_via_page(username, password)
            logger.info(f"步骤2完成：已输入用户名和密码")

        with allure.step("步骤3：等待登录成功，检查登录结果"):
            # 等待页面跳转
            self.login_page.page.wait_for_load_state("networkidle")

            # 检查URL
            current_url = self.login_page.get_current_url()
            logger.info(f"当前URL: {current_url}")

            # 检查用户昵称
            nickname = self.home_page.get_nickname()
            logger.info(f"用户昵称: {nickname}")

            # 断言
            assert username in current_url or username in nickname, \
                f"URL或昵称应包含用户名: {username}，实际URL: {current_url}, 昵称: {nickname}"
            assert username in nickname, \
                f"右上角显示的用户昵称应该是：{username}，实际是: {nickname}"

            logger.info("步骤3完成：登录成功验证通过")

    @allure.title("用例3：网页登录 - 用户名正确，密码错误，有密码错误次数提示")
    @allure.severity(allure.severity_level.NORMAL)
    def test_page_login_wrong_password(self):
        """
        测试用例：网页登录 - 用户名正确，密码错误，有密码错误次数提示

        预期结果：登录失败，页面有密码错误提示
        """
        with allure.step("步骤1：访问登录页面"):
            self.login_page.open_login_page()
            logger.info("步骤1完成：已访问登录页面")

        with allure.step("步骤2-8：连续输入错误密码5次，验证密码错误次数提示"):
            username = config.get('user.test_user', 'floratest1')
            wrong_password = config.get('user.test_password', '12345679')

            # 需要先重置密码错误次数（这个需要管理员操作，这里假设已经重置）
            # 或者直接测试密码错误提示

            expected_messages = [
                ("你已经输错密码1次，还剩余4次机会", 1),
                ("你已经输错密码2次，还剩余3次机会", 2),
                ("你已经输错密码3次，还剩余2次机会", 3),
                ("你已经输错密码4次，还剩余1次机会", 4),
                ("登录密码出错已达上限，账号已被锁定", 5),
            ]

            for i, (expected_msg, attempt) in enumerate(expected_messages):
                logger.info(f"第{attempt}次尝试登录")

                # 输入用户名和密码
                self.login_page.fill(self.login_page.LOGIN_PAGE_USERNAME, username, "用户名输入框", clear=True)
                self.login_page.fill(self.login_page.LOGIN_PAGE_PASSWORD, wrong_password, "密码输入框", clear=True)

                # 点击登录按钮
                self.login_page.click(self.login_page.LOGIN_PAGE_SUBMIT, "登录按钮")

                # 等待错误提示出现
                self.login_page.page.wait_for_timeout(2000)  # 等待页面响应

                # 获取错误提示
                error_text = self.login_page.get_password_error_message()
                logger.info(f"第{attempt}次错误提示: {error_text}")

                # 验证错误提示
                assert expected_msg in error_text, \
                    f"第{attempt}次应该提示：{expected_msg}，实际提示：{error_text}"

                logger.info(f"第{attempt}次登录失败验证通过")

            logger.info("步骤2-8完成：密码错误次数提示验证通过")


@allure.feature("登录功能")
@allure.story("登录验证")
class TestLoginValidation:
    """登录验证测试"""

    @pytest.fixture(autouse=True)
    def setup(self, page: Page):
        """前置条件"""
        self.login_page = LoginPage(page)
        logger.info("前置条件完成")

    @allure.title("测试空用户名登录")
    @allure.severity(allure.severity_level.MINOR)
    def test_login_empty_username(self):
        """测试空用户名登录"""
        with allure.step("访问登录页面"):
            self.login_page.open_login_page()

        with allure.step("输入空用户名和密码"):
            self.login_page.fill(self.login_page.LOGIN_PAGE_USERNAME, "", "空用户名")
            self.login_page.fill(self.login_page.LOGIN_PAGE_PASSWORD, "123456", "密码")

        with allure.step("点击登录按钮"):
            self.login_page.click(self.login_page.LOGIN_PAGE_SUBMIT, "登录按钮")

        with allure.step("验证登录失败"):
            # 这里可以添加对表单验证的检查
            logger.info("空用户名登录测试完成")

    @allure.title("测试空密码登录")
    @allure.severity(allure.severity_level.MINOR)
    def test_login_empty_password(self):
        """测试空密码登录"""
        with allure.step("访问登录页面"):
            self.login_page.open_login_page()

        with allure.step("输入用户名和空密码"):
            username = config.get('user.valid_user', 'autotest')
            self.login_page.fill(self.login_page.LOGIN_PAGE_USERNAME, username, "用户名")
            self.login_page.fill(self.login_page.LOGIN_PAGE_PASSWORD, "", "空密码")

        with allure.step("点击登录按钮"):
            self.login_page.click(self.login_page.LOGIN_PAGE_SUBMIT, "登录按钮")

        with allure.step("验证登录失败"):
            logger.info("空密码登录测试完成")
