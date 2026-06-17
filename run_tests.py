"""
百度首页 UI 自动化测试运行入口
"""
import os
import sys
import json
import pytest
from datetime import datetime


def run_tests():
    report_dir = os.path.join(os.path.dirname(__file__), "reports")
    os.makedirs(report_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    html_report = os.path.join(report_dir, f"baidu_test_report_{timestamp}.html")

    data_file = os.path.join(os.path.dirname(__file__), "test_data.json")
    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    cases = data["test_cases"]

    sep = "=" * 60
    print()
    print(sep)
    print("  百度首页 UI 自动化测试")
    print(f"  测试用例: {len(cases)} 个")
    categories = {}
    for c in cases:
        categories[c["category"]] = categories.get(c["category"], 0) + 1
    for cat, cnt in categories.items():
        print(f"    - {cat}: {cnt} 个")
    print(f"  报告: {html_report}")
    print(sep)
    print()

    args = [
        os.path.join(os.path.dirname(__file__), "test_baidu_homepage.py"),
        "-v", "--tb=short",
        "--html", html_report, "--self-contained-html",
    ]

    # Pass through --headless if provided
    if "--headless" in sys.argv:
        args.append("--headless")

    exit_code = pytest.main(args)

    print()
    print(sep)
    if exit_code == 0:
        print("  全部通过！")
    else:
        print(f"  退出码: {exit_code}")
    print(f"  报告: {html_report}")
    print(f"  打开: file://{html_report}")
    print(sep)
    return exit_code


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    try:
        import pytest_html
    except ImportError:
        print("安装 pytest-html ...")
        os.system(f"{sys.executable} -m pip install pytest-html")
    sys.exit(run_tests())
