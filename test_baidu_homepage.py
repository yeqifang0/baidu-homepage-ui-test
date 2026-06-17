"""
百度首页 UI 自动化测试 - 数据驱动测试脚本
从 test_data.json 读取测试用例，驱动执行和校验
"""
import json
import os
import logging
import pytest
from pathlib import Path

from baidu_home_page import BaiduHomePage, ActionHandler

logger = logging.getLogger(__name__)

# 测试数据文件路径
DATA_FILE = Path(__file__).parent / "test_data.json"


def load_test_data():
    """加载测试数据"""
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def get_test_cases_by_category():
    """按类别分组测试用例"""
    data = load_test_data()
    cases = data["test_cases"]
    grouped = {}
    for case in cases:
        cat = case["category"]
        if cat not in grouped:
            grouped[cat] = []
        grouped[cat].append(case)
    return grouped, data["meta"]


# 所有测试用例列表（用于参数化）
all_cases, meta = load_test_data()["test_cases"], load_test_data()["meta"]


@pytest.mark.parametrize(
    "case",
    all_cases,
    ids=lambda c: c["test_id"],
)
def test_baidu_homepage(baidu_home, case):
    """
    数据驱动测试百度首页
    从 test_data.json 读取测试用例并执行
    """
    test_id = case["test_id"]
    description = case["description"]
    priority = case.get("priority", "P2")

    logger.info(f"[{test_id}]({priority}) {description}")

    handler = ActionHandler(baidu_home)
    result = handler.execute(case)

    logger.info(f"  -> {result['status']}: {result.get('message', result.get('actual', ''))}")

    assert result["status"] == "PASS", (
        f"[{test_id}] {description}\n"
        f"  失败原因: {result.get('message', '')}"
    )


# 以下是按类别单独运行的便捷测试函数，方便调试

def pytest_generate_tests(metafunc):
    """动态生成按类别的测试方法"""
    if "category_cases" in metafunc.fixturenames:
        grouped, _ = get_test_cases_by_category()
        # 在参数中注入类别名和用例列表
        metafunc.parametrize(
            "category_name,category_cases",
            [(k, v) for k, v in grouped.items()],
            ids=list(grouped.keys()),
        )


def test_by_category(baidu_home, category_name, category_cases):
    """按类别批量执行测试用例"""
    logger.info(f"\n{'='*50}")
    logger.info(f"测试类别: {category_name} ({len(category_cases)} 个用例)")
    logger.info(f"{'='*50}")

    handler = ActionHandler(baidu_home)
    passed = 0
    failed = 0
    errors = []

    for case in category_cases:
        test_id = case["test_id"]
        description = case["description"]
        result = handler.execute(case)

        if result["status"] == "PASS":
            passed += 1
            logger.info(f"  ✓ [{test_id}] {description}")
        else:
            failed += 1
            errors.append((test_id, description, result["message"]))
            logger.error(f"  ✗ [{test_id}] {description}: {result['message']}")

    logger.info(f"\n类别 [{category_name}] 结果: 通过 {passed}, 失败 {failed}/{len(category_cases)}")

    if errors:
        error_msg = "\n".join(
            f"  [{tid}] {desc}: {msg}" for tid, desc, msg in errors
        )
        pytest.fail(f"类别 [{category_name}] 中有 {failed} 个用例失败:\n{error_msg}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    data = load_test_data()
    print(f"测试数据集: {len(data['test_cases'])} 个用例")
    categories = {}
    for c in data["test_cases"]:
        categories.setdefault(c["category"], []).append(c["test_id"])
    for cat, ids in categories.items():
        print(f"  {cat}: {len(ids)} 个用例 - {', '.join(ids)}")
