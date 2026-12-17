#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试执行入口脚本
支持命令行参数配置，可指定浏览器、无头模式等
自动生成Allure HTML测试报告
通过配置文件配置Allure路径，支持跨平台
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
import platform
from config.setting import config
from loguru import logger

# 添加项目根目录到Python路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def get_system_info():
    """
    获取当前操作系统信息

    Returns:
        dict: 包含系统名称、类型等信息
    """
    system = platform.system().lower()

    if system == "windows":
        return {
            "name": "Windows",
            "executable": "allure.bat",
            "path_separator": "\\"
        }
    elif system == "darwin":
        return {
            "name": "macOS",
            "executable": "allure",
            "path_separator": "/"
        }
    elif system == "linux":
        return {
            "name": "Linux",
            "executable": "allure",
            "path_separator": "/"
        }
    else:
        return {
            "name": system,
            "executable": "allure",
            "path_separator": "/"
        }


def is_command_available(cmd: str) -> bool:
    """检查命令是否可用"""
    return shutil.which(cmd) is not None


def get_allure_command():
    """
    获取Allure命令

    Returns:
        str: Allure命令路径
    """

    # 从配置文件中获取Allure命令
    allure_cmd = config.get('allure.command', 'allure')

    # 如果只是命令名（不在路径中），直接返回
    if not os.path.dirname(allure_cmd):
        return allure_cmd

    # 如果是完整路径，检查文件是否存在
    if Path(allure_cmd).exists():
        return allure_cmd

    # 尝试在系统PATH中查找
    if is_command_available(allure_cmd):
        return allure_cmd

    # 尝试根据系统类型添加后缀
    system_info = get_system_info()
    if not allure_cmd.endswith(system_info["executable"]):
        allure_cmd_with_ext = allure_cmd + system_info["executable"]
        if Path(allure_cmd_with_ext).exists():
            return allure_cmd_with_ext
        if is_command_available(allure_cmd_with_ext):
            return allure_cmd_with_ext

    # 返回原始命令，让系统报错
    return allure_cmd


def run_allure_command(args: list) -> subprocess.CompletedProcess:
    """
    运行Allure命令

    Args:
        args: Allure命令参数列表

    Returns:
        subprocess.CompletedProcess: 命令执行结果
    """
    allure_cmd = get_allure_command()
    cmd = [allure_cmd] + args

    print(f"执行命令: {' '.join(cmd)}")

    result = subprocess.run(
        cmd,
        cwd=project_root,
        shell=True,
        capture_output=True,
        text=True
    )

    return result


def generate_allure_report():
    """
    生成Allure HTML报告
    """

    # 获取配置
    xml_dir = Path(config.get('allure.report.result_dir', './report/xml'))
    html_dir = Path(config.get('allure.report.html_dir', './report/html'))

    # 检查XML报告是否存在
    if not xml_dir.exists():
        logger.error(f"Allure XML报告目录不存在: {xml_dir}")
        logger.error("请确保测试已运行并生成了Allure结果")
        return False

    xml_files = list(xml_dir.glob("*.xml"))
    if not xml_files:
        logger.error(f"Allure XML报告目录为空: {xml_dir}")
        logger.error("请确保测试已运行并生成了Allure结果")
        return False

    logger.info(f"找到 {len(xml_files)} 个Allure XML报告文件")

    # 生成Allure HTML报告
    try:
        # 确保输出目录存在
        html_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"\n正在生成Allure HTML报告...")
        logger.info(f"  结果目录: {xml_dir}")
        logger.info(f"  报告目录: {html_dir}")

        # 使用Allure generate命令生成HTML报告
        result = run_allure_command([
            "generate",
            str(xml_dir),
            "-o",
            str(html_dir),
            "--clean"
        ])

        if result.returncode == 0:
            logger.info(f"\n{'=' * 60}")
            logger.info(f"Allure HTML报告生成成功!")
            logger.info(f"{'=' * 60}")
            logger.info(f"报告目录: {html_dir}")
            logger.info(f"\n查看报告方式:")
            logger.info(f"  方式1: 在浏览器中打开: {html_dir / 'index.html'}")
            logger.info(f"  方式2: 使用命令: {get_allure_command()} serve {html_dir}")
            return True
        else:
            logger.error(f"Allure报告生成失败: {result.stderr}")
            if result.stdout:
                logger.info(f"输出: {result.stdout}")
            return False

    except Exception as e:
        print(f"生成Allure报告时出错: {e}")
        return False


def run_tests(
    browser: str = "chromium",
    headless: bool = False,
    markers: str = "",
    keyword: str = "",
    parallel: int = 1,
    reruns: int = 1,
    generate_report: bool = True
):
    """
    运行测试

    Args:
        browser: 浏览器名称 (chromium, firefox, webkit)
        headless: 是否无头模式
        markers: pytest标记过滤
        keyword: pytest关键字过滤
        parallel: 并行运行数量
        reruns: 失败重试次数
        generate_report: 是否生成HTML报告
    """
    # 检查pytest是否可用
    if not is_command_available("pytest"):
        logger.error("错误: pytest命令未找到。请确保已安装pytest或已激活虚拟环境。")
        logger.error("提示: 如果使用虚拟环境，请运行: venv\\Scripts\\activate")
        return 1

    # 获取Allure配置
    allure_result_dir = config.get('allure.report.result_dir', './report/xml')

    # 构建pytest命令列表
    cmd_list = ["pytest"]

    # 显式添加Allure相关参数（确保报告正确生成）
    cmd_list.extend([f"--alluredir={allure_result_dir}", "--clean-alluredir"])

    # 注意: --browser 参数由 pytest-playwright 插件提供
    # 浏览器通过配置文件 config/config.yaml 设置
    if headless:
        cmd_list.append("--headless")

    # 添加标记过滤
    if markers:
        cmd_list.extend(["-m", markers])

    # 添加关键字过滤
    if keyword:
        cmd_list.extend(["-k", keyword])

    # 添加并行运行
    if parallel > 1:
        cmd_list.extend(["-n", str(parallel)])

    # 添加失败重试
    if reruns > 1:
        cmd_list.extend(["--reruns", str(reruns)])

    # 显示系统信息
    system_info = get_system_info()
    logger.info("=" * 60)
    logger.info("UI自动化测试执行")
    logger.info("=" * 60)
    logger.info(f"操作系统: {system_info['name']}")
    logger.info(f"浏览器: {browser}")
    logger.info(f"无头模式: {headless}")
    logger.info(f"标记过滤: {markers or '无'}")
    logger.info(f"关键字过滤: {keyword or '无'}")
    logger.info(f"并行数: {parallel}")
    logger.info(f"重试次数: {reruns}")
    logger.info("=" * 60)

    # 执行pytest (使用shell=True以兼容Windows)
    result = subprocess.run(
        cmd_list,
        cwd=project_root,
        shell=True,
        stdout=sys.stdout,
        stderr=subprocess.STDOUT
    )
    return_code = result.returncode

    # 生成HTML报告
    if generate_report:
        print("\n" + "=" * 60)
        print("开始生成测试报告...")
        print("=" * 60)

        # 生成Allure报告
        generate_allure_report()

    return return_code


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="UI自动化测试执行器")
    # 浏览器配置已移至 config/config.yaml
    # 如需切换浏览器，请修改 config/config.yaml 中的 browser.name
    parser.add_argument("--headless", action="store_true",
                        help="无头模式运行")
    parser.add_argument("--markers", "-m", default="",
                        help="Pytest标记过滤")
    parser.add_argument("--keyword", "-k", default="",
                        help="Pytest关键字过滤")
    parser.add_argument("--parallel", "-n", type=int, default=1,
                        help="并行测试数量")
    parser.add_argument("--reruns", "-r", type=int, default=1,
                        help="失败重试次数")
    parser.add_argument("--no-report", action="store_true",
                        help="跳过HTML报告生成")
    parser.add_argument("--check-allure", action="store_true",
                        help="检查Allure CLI是否已安装")

    args = parser.parse_args()

    # 浏览器从配置文件读取
    from config.setting import config
    browser = config.get('browser.name', 'chromium')

    return run_tests(
        browser=browser,
        headless=args.headless,
        markers=args.markers,
        keyword=args.keyword,
        parallel=args.parallel,
        reruns=args.reruns,
        generate_report=not args.no_report
    )


if __name__ == "__main__":
    sys.exit(main() or 0)
