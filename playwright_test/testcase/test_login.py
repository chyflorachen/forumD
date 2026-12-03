from playwright.sync_api import sync_playwright
import time

def test_login():
    """自动化登录流程测试"""
    with sync_playwright() as p:
        # 启动浏览器
        browser = p.chromium.launch(headless=False)
        
        # 创建新页面
        page = browser.new_page()
        
        # 访问登录页面
        print("正在访问登录页面...")
        page.goto("https://testforgeplus.trustie.net/login")
        
        # 等待页面加载
        page.wait_for_load_state("networkidle")
        
        # 输入用户名
        print("正在输入用户名...")
        page.fill('input[name="username"]', "floraachy")
        
        # 输入密码
        print("正在输入密码...")
        page.fill('input[name="password"]', "12345678")
        
        # 点击登录按钮
        print("正在点击登录按钮...")
        page.click('button[type="submit"]')
        
        # 等待页面跳转
        page.wait_for_load_state("networkidle")
        
        # 验证是否成功跳转到个人主页
        current_url = page.url
        print(f"当前页面 URL: {current_url}")
        
        if current_url == "https://testforgeplus.trustie.net/floraachy":
            print("✅ 登录成功！已跳转到个人主页")
        else:
            print(f"⚠️  URL 未匹配，当前 URL: {current_url}")
        
        # 保存截图
        page.screenshot(path="login_success.png")
        print("截图已保存为 login_success.png")
        
        # 等待用户观察
        time.sleep(3)
        
        # 关闭浏览器
        browser.close()
        print("测试完成！")

if __name__ == "__main__":
    test_login()
