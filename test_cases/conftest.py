# Pytest配置文件
import pytest
import allure
import time
from datetime import datetime
from pathlib import Path
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from config.setting import config
from common.logger import logger
from common.dingtalk import dingtalk_notifier
from common.utils import format_duration, get_project_root


# 测试结果统计
test_results = {
    "total": 0,
    "passed": 0,
    "failed": 0,
    "skipped": 0,
    "start_time": None,
    "end_time": None,
    "duration": 0
}


@pytest.fixture(scope="session")
def browser_config():
    """浏览器配置"""
    return {
        "name": config.get('browser.name', 'chromium'),
        "headless": config.get('env.headless', False),
        "viewport": config.get('browser.viewport', {'width': 1920, 'height': 1080}),
        "timeout": config.get('env.timeout', 30000)
    }


@pytest.fixture(scope="session")
def playwright_instance():
    """Playwright实例"""
    logger.info("启动Playwright")
    with sync_playwright() as p:
        yield p
    logger.info("关闭Playwright")


@pytest.fixture(scope="session")
def browser(playwright_instance, browser_config):
    """浏览器实例"""
    browser_name = browser_config["name"]
    headless = browser_config["headless"]

    logger.info(f"启动浏览器: {browser_name}, 无头模式: {headless}")

    if browser_name == "chromium":
        browser = playwright_instance.chromium.launch(headless=headless)
    elif browser_name == "firefox":
        browser = playwright_instance.firefox.launch(headless=headless)
    elif browser_name == "webkit":
        browser = playwright_instance.webkit.launch(headless=headless)
    else:
        raise ValueError(f"不支持的浏览器: {browser_name}")

    yield browser
    browser.close()
    logger.info("浏览器已关闭")


@pytest.fixture(scope="function")
def context(browser, browser_config):
    """浏览器上下文"""
    context = browser.new_context(
        viewport=browser_config["viewport"],
        locale="zh-CN"
    )
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context):
    """页面实例"""
    page = context.new_page()
    # 设置默认超时
    page.set_default_timeout(config.get('env.timeout', 30000))
    yield page
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Pytest钩子：生成测试报告
    用于在测试失败时自动截图
    """
    outcome = yield
    report = outcome.get_result()

    # 仅在测试用例执行阶段（call）处理
    if report.when == "call":
        # 更新统计
        test_results["total"] += 1
        if report.passed:
            test_results["passed"] += 1
            logger.info(f"测试通过: {item.name}")
        elif report.failed:
            test_results["failed"] += 1
            logger.error(f"测试失败: {item.name}")

            # 失败时截图
            page = item.funcargs.get("page")
            if page:
                try:
                    screenshot_name = f"failed_{item.name}_{int(time.time())}"
                    logger.error(f"正在为失败的测试截图: {screenshot_name}")

                    # 截图
                    screenshot_dir = get_project_root() / "logs" / "screenshots"
                    screenshot_dir.mkdir(parents=True, exist_ok=True)
                    screenshot_path = screenshot_dir / f"{screenshot_name}.png"

                    page.screenshot(path=str(screenshot_path), full_page=True)

                    # 添加到Allure报告
                    with open(screenshot_path, 'rb') as f:
                        allure.attach(
                            f.read(),
                            name=f"失败截图 - {item.name}",
                            attachment_type=allure.attachment_type.PNG
                        )

                    logger.error(f"截图已保存: {screenshot_path}")
                except Exception as e:
                    logger.error(f"截图失败: {str(e)}")
        elif report.skipped:
            test_results["skipped"] += 1


def pytest_sessionstart(session):
    """测试会话开始"""
    test_results["start_time"] = time.time()
    logger.info("=" * 50)
    logger.info("开始执行UI自动化测试")
    logger.info("=" * 50)


def pytest_sessionfinish(session, exitstatus):
    """测试会话结束"""
    test_results["end_time"] = time.time()
    test_results["duration"] = test_results["end_time"] - test_results["start_time"]

    logger.info("=" * 50)
    logger.info("UI自动化测试执行完成")
    logger.info(f"总计: {test_results['total']} 个用例")
    logger.info(f"通过: {test_results['passed']} 个")
    logger.info(f"失败: {test_results['failed']} 个")
    logger.info(f"跳过: {test_results['skipped']} 个")
    logger.info(f"耗时: {format_duration(test_results['duration'])}")
    logger.info("=" * 50)

    # 发送钉钉通知
    try:
        dingtalk_notifier.send_test_result(
            total=test_results["total"],
            passed=test_results["passed"],
            failed=test_results["failed"],
            skipped=test_results["skipped"],
            duration=test_results["duration"],
            report_url=""
        )
    except Exception as e:
        logger.error(f"钉钉通知发送失败: {str(e)}")


def pytest_addoption(parser):
    """添加自定义命令行选项"""
    # 注意: --browser 和 --headless 参数由 pytest-playwright 插件提供
    # 这里不再重复定义，避免参数冲突
    pass

