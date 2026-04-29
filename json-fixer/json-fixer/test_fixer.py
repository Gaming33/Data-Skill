#!/usr/bin/env python3
"""测试JSON修复工具"""

from json_fixer import JSONFixer


def test_cases():
    """测试各种JSON修复场景"""
    fixer = JSONFixer()

    test_data = [
        # 测试1: 缺少闭括号
        {
            "name": "缺少闭括号",
            "input": '{"name": "test", "data": [1, 2, 3',
            "remove_ws": False
        },
        # 测试2: 多余逗号
        {
            "name": "多余逗号",
            "input": '{"name": "test", "data": [1, 2, 3,],}',
            "remove_ws": False
        },
        # 测试3: 缺少引号的键名
        {
            "name": "缺少引号的键名",
            "input": '{name: "test", age: 25}',
            "remove_ws": False
        },
        # 测试4: 需要去除空格和换行
        {
            "name": "去除空格换行",
            "input": '''{
                "name": "test",
                "data": {
                    "items": [1, 2, 3]
                }
            }''',
            "remove_ws": True
        },
        # 测试5: 多余的闭括号
        {
            "name": "多余的闭括号",
            "input": '{"name": "test"}}',
            "remove_ws": False
        },
        # 测试6: 综合问题
        {
            "name": "综合问题",
            "input": '{name: "test", data: [1,2,3,,], extra: {inner: "value"',
            "remove_ws": False
        },
    ]

    print("=" * 60)
    print("JSON修复工具测试")
    print("=" * 60)

    for i, test in enumerate(test_data, 1):
        print(f"\n测试 {i}: {test['name']}")
        print("-" * 40)
        print(f"输入: {test['input']}")

        # 校验原始
        is_valid, error = fixer.validate(test['input'])
        print(f"原始状态: {'✓ 正确' if is_valid else '✗ 错误'}")
        if error:
            print(f"  错误: {error}")

        # 修复
        fixed, fixes = fixer.auto_fix(test['input'], test['remove_ws'])

        print(f"修复操作: {fixes if fixes else '无'}")

        # 校验修复后
        is_valid_after, error_after = fixer.validate(fixed)
        print(f"修复状态: {'✓ 正确' if is_valid_after else '✗ 仍有问题'}")

        if is_valid_after:
            formatted, _ = fixer.format_json(fixed)
            print(f"结果: {formatted}")
        else:
            print(f"结果: {fixed}")
            if error_after:
                print(f"  错误: {error_after}")


if __name__ == '__main__':
    test_cases()
