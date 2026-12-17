import asyncio
import random
import string
from playwright.async_api import async_playwright


async def auto_login_and_create_project():
    # 随机生成项目名称、标识等信息的辅助函数
    def generate_random_text(length=8):
        return ''.join(random.choices(string.ascii_lowercase, k=length))

    # 项目信息数据
    projects_categories = ["人工智能", "大数据", "物联网", "区块链", "云计算"]
    projects_languages = ["Python", "Java", "Go", "JavaScript", "C++"]
    licenses = ["MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause"]

    async with async_playwright() as p:
        # 启动浏览器
        browser = await p.chromium.launch(headless=False)  # False 表示显示浏览器窗口
        page = await browser.new_page()

        try:
            # 1. 导航到登录页面
            print("正在访问登录页面...")
            await page.goto("https://testforgeplus.trustie.net/login")

            # 2. 输入用户名和密码
            print("正在输入登录信息...")
            await page.fill('input[name="username"]', "floraachy")
            await page.fill('input[name="password"]', "12345678")

            # 3. 点击登录按钮
            print("正在点击登录按钮...")
            await page.click('button[type="submit"]')

            # 等待登录成功（等待跳转到个人主页）
            await page.wait_for_url("https://testforgeplus.trustie.net/floraachy")
            print("登录成功！")

            # 4. 点击"参与项目"链接
            print("正在访问参与项目页面...")
            await page.click('text="参与项目"')
            await page.wait_for_url("https://testforgeplus.trustie.net/floraachy/projects")
            print("已进入项目列表页面！")

            # 5. 点击"新建"按钮
            print("正在点击新建项目按钮...")
            await page.click('button:has-text("新建")')
            await page.wait_for_selector('button:has-text("新建项目")')
            await page.click('button:has-text("新建项目")')

            # 等待新建项目页面加载完成
            await page.wait_for_url("https://testforgeplus.trustie.net/projects/deposit/new")
            print("已进入新建项目页面！")

            # 6. 填写项目信息
            random_name = f"test-project-{generate_random_text(4)}"
            random_identifier = f"test_project_{generate_random_text(6)}"

            print(f"正在填写项目信息...")
            await page.fill('input[name="project[name]"]', random_name)
            await page.fill('input[name="project[path]"]', random_identifier)
            await page.fill('textarea[name="project[description]"]',
                            f"这是一个自动生成的测试项目 - {random_name}")

            # 7. 处理各项选项
            # 选择 .gitignore
            print("正在选择gitignore模板...")
            await page.click('text="请选择.gitignore..."')
            await page.click('xpath=//li[normalize-space(text())="Node"]')  # 随机选择Node

            # 选择开源许可证
            print("正在选择开源许可证...")
            await page.click('text="请选择开源许可证..."')
            await page.click('xpath=//li[normalize-space(text())="MIT"]')

            # 选择项目类别
            print("正在选择项目类别...")
            random_category = random.choice(projects_categories)
            await page.click('text="请选择项目类别..."')
            await page.click(f'xpath=//li[normalize-space(text())="{random_category}"]')

            # 选择项目语言
            print("正在选择项目语言...")
            random_language = random.choice(projects_languages)
            await page.click('text="请选择项目语言..."')
            await page.click(f'xpath=//li[normalize-space(text())="{random_language}"]')

            # 8. 勾选"将项目设为私有"
            print("正在设置项目为私有...")
            await page.check('input[type="checkbox"][value="true"]')  # 假设这是私有项目复选框

            # 9. 点击"创建项目"按钮
            print("正在创建项目...")
            await page.click('button:has-text("创建项目")')

            # 等待项目创建完成
            await page.wait_for_url(
                lambda url: url.startswith("https://testforgeplus.trustie.net/") and "/projects/" in url)
            print(f"项目创建成功！项目URL: {page.url}")

            # 10. 取证页面标题
            page_title = await page.title()
            print(f"项目创建完成页面标题: {page_title}")

        except Exception as e:
            print(f"发生错误: {e}")
        finally:
            # 等待用户观察结果
            await asyncio.sleep(5)
            print("正在关闭浏览器...")
            await browser.close()


if __name__ == "__main__":
    asyncio.run(auto_login_and_create_project())
