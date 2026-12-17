import requests
import json


def connect_to_playwright_mcp(mcp_url="http://127.0.0.1:8931/sse"):
    """
    连接到 Playwright MCP 服务器
    :param mcp_url: MCP 服务器地址
    :return: 服务器响应
    """
    try:
        # 发送请求到 MCP 服务器
        response = requests.get(mcp_url, timeout=10)

        # 检查响应状态
        if response.status_code == 200:
            print("✅ 成功连接到 Playwright MCP 服务器")
            return response.json()
        else:
            print(f"❌ 连接失败，状态码: {response.status_code}")
            return None

    except requests.exceptions.RequestException as e:
        print(f"💥 连接过程中发生异常: {e}")
        return None


# 使用示例
if __name__ == "__main__":
    mcp_response = connect_to_playwright_mcp()
    if mcp_response:
        print("服务器响应:")
        print(json.dumps(mcp_response, indent=2, ensure_ascii=False))