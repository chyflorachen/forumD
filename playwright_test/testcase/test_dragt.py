import asyncio
from playwright.async_api import async_playwright


async def visit_webpage_detail(target_url, screenshot=False, output_path="detail_page.png"):
    async with async_playwright() as p:
        # 1. 启动浏览器（headless=False 会弹出界面，适合调试；True 适合后台/服务器）
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()

        # 2. 创建页面（如需携带 Cookie/Headers，可在此注入）
        # await context.add_cookies([{"name": "autologin_trustie", "value": "...", "domain": "testgetway.trustie.net"}])
        # await context.set_extra_http_headers({
        #     "Accept-Language": "zh-CN,zh;q=0.9",
        #     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..."
        # })

        page = await context.new_page()

        try:
            print(f"🚀 正在访问: {target_url}")
            # 等待网络空闲，确保 JS 动态渲染完成
            await page.goto(target_url, wait_until="networkidle")

            # 可选：等待特定元素出现（按需修改选择器）
            # await page.wait_for_selector("article, .content, .post-body, h1")

            # 3. 获取基础信息
            page_title = await page.title()
            print(f"📄 页面标题: {page_title}")

            # 4. 提取正文文本示例（按实际网页结构调整选择器）
            # content = await page.inner_text("article, .content, main, .post-content")
            # if content:
            #     print(f"📝 正文预览: {content[:300]}...")

            # 5. 截图保存（可选）
            if screenshot:
                await page.screenshot(path=output_path, full_page=True)
                print(f"📸 截图已保存至: {output_path}")

        except Exception as e:
            print(f"❌ 访问异常: {e}")
        finally:
            await browser.close()
            print("✅ 任务结束，浏览器已关闭。")


if __name__ == "__main__":
    # 🔽 替换为你需要访问的详情页 URL
    TARGET_URL = "https://testforgeplus.trustie.net/zone/NSCC/newdetail/2993"

    # 启动运行
    asyncio.run(visit_webpage_detail(TARGET_URL, screenshot=True))
