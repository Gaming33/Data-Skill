#!/usr/bin/env python3
"""
JSON格式校验和自动修复工具
支持：补全符号、层级变更、多余符号删除、去除空格和换行符
"""

import json
import re
import sys
from typing import Tuple, Optional, List


class JSONFixer:
    """JSON修复器"""

    def __init__(self):
        self.errors = []

    def validate(self, json_str: str) -> Tuple[bool, Optional[str]]:
        """
        校验JSON格式

        Returns:
            (是否有效, 错误信息)
        """
        self.errors = []
        try:
            json.loads(json_str)
            return True, None
        except json.JSONDecodeError as e:
            self.errors.append(str(e))
            return False, str(e)

    def remove_whitespace(self, json_str: str) -> str:
        """去除多余空格和换行符（保留字符串内部的空格）"""
        # 先处理字符串外部的空白
        result = []
        in_string = False
        escape_next = False
        string_char = None

        for char in json_str:
            if escape_next:
                result.append(char)
                escape_next = False
                continue

            if char == '\\' and in_string:
                result.append(char)
                escape_next = True
                continue

            if char in '"\'':
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                result.append(char)
                continue

            if in_string:
                result.append(char)
            elif char not in ' \t\n\r':
                result.append(char)

        return ''.join(result)

    def fix_quotes(self, json_str: str) -> str:
        """修复引号问题"""
        # 修复键名缺少引号的情况 {"key": "value"} -> {"key": "value"}
        # 匹配 {key: 或 ,key: 的模式，给键名加引号
        json_str = re.sub(r'([{\[,])\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*:', r'\1"\2":', json_str)

        return json_str

    def fix_brackets(self, json_str: str) -> str:
        """修复括号匹配问题"""
        stack = []
        pairs = {'{': '}', '[': ']', '(': ')'}
        reverse_pairs = {v: k for k, v in pairs.items()}
        in_string = False
        escape_next = False
        string_char = None
        remove_positions = set()

        # 统计括号并标记多余的闭括号
        for i, char in enumerate(json_str):
            if escape_next:
                escape_next = False
                continue

            if char == '\\' and in_string:
                escape_next = True
                continue

            if char in '"\'':
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                continue

            if in_string:
                continue

            if char in pairs:
                stack.append((char, i))
            elif char in reverse_pairs:
                if stack and stack[-1][0] == reverse_pairs[char]:
                    stack.pop()
                else:
                    # 多余的闭括号，标记删除位置
                    remove_positions.add(i)
                    self.errors.append(f"删除多余的闭括号 '{char}' 在位置 {i}")

        # 移除多余的闭括号
        result = ''.join(char for i, char in enumerate(json_str) if i not in remove_positions)

        # 补全缺失的闭括号
        final_result = result
        while stack:
            open_bracket, pos = stack.pop()
            close_bracket = pairs[open_bracket]
            final_result += close_bracket
            self.errors.append(f"补全缺失的闭括号 '{close_bracket}'")

        # 检查最终结果，尝试删除多余的开放括号
        # 如果结果是 {{...}} 或类似模式，尝试删除开头的多余括号
        if final_result.startswith('{{') and final_result.endswith('}}'):
            test_result = final_result[1:-1]  # 删除首尾各一个括号
            try:
                json.loads(test_result)
                self.errors.append("删除多余的开放括号 '{' 在开头")
                self.errors.append("删除多余的闭括号 '}' 在结尾")
                return test_result
            except json.JSONDecodeError:
                pass
        elif final_result.startswith('{{'):
            test_result = final_result[1:]  # 删除开头一个括号
            # 需要同时删除结尾一个闭括号才能平衡
            if final_result.endswith('}'):
                test_result = final_result[1:-1] + '}'
            try:
                json.loads(test_result)
                self.errors.append("删除多余的开放括号 '{' 在开头")
                return test_result
            except json.JSONDecodeError:
                pass

        return final_result

    def fix_trailing_commas(self, json_str: str) -> str:
        """修复多余的逗号（尾随逗号、连续逗号）"""
        result = []
        in_string = False
        escape_next = False
        string_char = None

        i = 0
        while i < len(json_str):
            char = json_str[i]

            if escape_next:
                result.append(char)
                escape_next = False
                i += 1
                continue

            if char == '\\' and in_string:
                result.append(char)
                escape_next = True
                i += 1
                continue

            if char in '"\'':
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                result.append(char)
                i += 1
                continue

            if in_string:
                result.append(char)
                i += 1
                continue

            # 检测逗号
            if char == ',':
                # 跳过后续连续逗号
                comma_count = 0
                while i + 1 < len(json_str):
                    # 跳过空白
                    j = i + 1
                    while j < len(json_str) and json_str[j] in ' \t\n\r':
                        j += 1
                    if j < len(json_str) and json_str[j] == ',':
                        comma_count += 1
                        i = j
                    else:
                        break

                if comma_count > 0:
                    self.errors.append(f"删除 {comma_count} 个多余的逗号")

                # 检查下一个非空白字符是否是 } 或 ]
                j = i + 1
                while j < len(json_str) and json_str[j] in ' \t\n\r':
                    j += 1

                if j < len(json_str) and json_str[j] in '}]':
                    # 逗号在 } 或 ] 前面，跳过
                    self.errors.append("删除尾随逗号")
                    i += 1
                    continue

                result.append(char)
                i += 1
                continue

            result.append(char)
            i += 1

        return ''.join(result)

    def fix_missing_commas(self, json_str: str) -> str:
        """修复缺失的逗号 - 检测 "" 模式（值结束+新键开始）并添加逗号"""
        result = []
        in_string = False
        escape_next = False
        string_char = None
        i = 0

        while i < len(json_str):
            char = json_str[i]

            if escape_next:
                result.append(char)
                escape_next = False
                i += 1
                continue

            if char == '\\' and in_string:
                result.append(char)
                escape_next = True
                i += 1
                continue

            if char in '"\'':
                if not in_string:
                    # 检查是否刚结束一个字符串值（前一个字符是引号）
                    if result and result[-1] in '"\'':
                        # 模式: "value""key" -> 需要添加逗号
                        result.append(',')
                        self.errors.append("补全缺失的逗号")
                    in_string = True
                    string_char = char
                elif char == string_char:
                    # 字符串结束
                    in_string = False
                    string_char = None
                result.append(char)
                i += 1
                continue

            if in_string:
                result.append(char)
                i += 1
                continue

            # 非字符串内部
            result.append(char)
            i += 1

        return ''.join(result)

    def fix_colons(self, json_str: str) -> str:
        """修复冒号问题 - 不做处理，避免干扰其他修复"""
        return json_str

    def fix_escape_sequences(self, json_str: str) -> str:
        """修复转义序列"""
        # 处理非法转义字符
        result = []
        in_string = False
        string_char = None
        valid_escapes = {'"', '\\', '/', 'b', 'f', 'n', 'r', 't', 'u'}

        i = 0
        while i < len(json_str):
            char = json_str[i]

            if char in '"\'' and (i == 0 or json_str[i-1] != '\\'):
                if not in_string:
                    in_string = True
                    string_char = char
                elif char == string_char:
                    in_string = False
                    string_char = None
                result.append(char)
            elif char == '\\' and in_string:
                result.append(char)
                if i + 1 < len(json_str):
                    next_char = json_str[i + 1]
                    if next_char not in valid_escapes and not next_char.isdigit():
                        # 非法转义，直接转义反斜杠
                        result.append('\\')
            else:
                result.append(char)

            i += 1

        return ''.join(result)

    def auto_fix(self, json_str: str, remove_ws: bool = False) -> Tuple[str, List[str]]:
        """
        自动修复JSON

        Args:
            json_str: 输入的JSON字符串
            remove_ws: 是否去除空格和换行符

        Returns:
            (修复后的JSON字符串, 修复记录列表)
        """
        self.errors = []
        # 去除首尾空白，避免换行符干扰
        result = json_str.strip()

        # 步骤1: 去除空格和换行符（如果要求）
        if remove_ws:
            result = self.remove_whitespace(result)
            self.errors.append("已去除空格和换行符")

        # 步骤2: 修复引号
        result = self.fix_quotes(result)

        # 步骤3: 修复转义序列
        result = self.fix_escape_sequences(result)

        # 步骤4: 修复冒号
        result = self.fix_colons(result)

        # 步骤5: 修复缺失的逗号
        result = self.fix_missing_commas(result)

        # 步骤6: 移除尾随逗号
        result = self.fix_trailing_commas(result)

        # 步骤7: 修复括号匹配
        result = self.fix_brackets(result)

        return result, self.errors

    def format_json(self, json_str: str, indent: int = 2) -> Tuple[str, bool]:
        """
        格式化JSON（美化输出）

        Returns:
            (格式化后的JSON, 是否成功)
        """
        try:
            data = json.loads(json_str)
            return json.dumps(data, indent=indent, ensure_ascii=False), True
        except json.JSONDecodeError:
            return json_str, False

    def compress(self, json_str: str) -> Tuple[str, bool]:
        """
        压缩JSON为单行输出

        Returns:
            (压缩后的JSON, 是否成功)
        """
        try:
            data = json.loads(json_str)
            return json.dumps(data, separators=(',', ':'), ensure_ascii=False), True
        except json.JSONDecodeError:
            return json_str, False


def interactive_mode():
    """交互模式"""
    fixer = JSONFixer()
    print("=" * 50)
    print("JSON格式校验和自动修复工具")
    print("=" * 50)
    print("输入JSON内容（输入空行结束）：")

    lines = []
    while True:
        try:
            line = input()
            if line == "":
                break
            lines.append(line)
        except EOFError:
            break

    json_input = '\n'.join(lines)

    if not json_input.strip():
        print("错误：输入为空")
        return

    print("\n" + "=" * 50)
    print("原始输入：")
    print(json_input)

    # 校验
    is_valid, error = fixer.validate(json_input)
    print("\n" + "=" * 50)
    if is_valid:
        print("✓ JSON格式正确")
    else:
        print("✗ JSON格式错误：", error)

    # 自动修复
    print("\n" + "=" * 50)
    print("是否去除空格和换行符？(y/n，默认n): ", end="")
    try:
        choice = input().strip().lower()
        remove_ws = choice == 'y'
    except:
        remove_ws = False

    fixed_json, fixes = fixer.auto_fix(json_input, remove_ws)

    print("\n修复操作：")
    for fix in fixes:
        print(f"  - {fix}")

    # 再次校验
    is_valid_after, error_after = fixer.validate(fixed_json)
    print("\n" + "=" * 50)
    if is_valid_after:
        print("✓ 修复后JSON格式正确")
        print("\n修复后的JSON：")
        formatted, _ = fixer.format_json(fixed_json)
        print(formatted)
    else:
        print("✗ 修复后仍有问题：", error_after)
        print("\n修复后的JSON（可能有误）：")
        print(fixed_json)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='JSON格式校验和自动修复工具')
    parser.add_argument('file', nargs='?', help='JSON文件路径')
    parser.add_argument('-f', '--fix', action='store_true', help='自动修复')
    parser.add_argument('-w', '--remove-whitespace', action='store_true',
                        help='去除空格和换行符')
    parser.add_argument('-o', '--output', help='输出文件路径')
    parser.add_argument('-p', '--pretty', action='store_true', help='美化输出')
    parser.add_argument('-c', '--compress', action='store_true', help='压缩为单行输出')
    parser.add_argument('-i', '--interactive', action='store_true', help='交互模式')

    args = parser.parse_args()

    fixer = JSONFixer()

    # 交互模式
    if args.interactive or (not args.file and sys.stdin.isatty()):
        interactive_mode()
        return

    # 读取输入
    if args.file:
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                json_input = f.read()
        except FileNotFoundError:
            print(f"错误：文件 '{args.file}' 不存在")
            sys.exit(1)
    else:
        json_input = sys.stdin.read()

    # 校验
    is_valid, error = fixer.validate(json_input)

    if not args.fix:
        if is_valid:
            print("✓ JSON格式正确")
            if args.pretty:
                formatted, _ = fixer.format_json(json_input)
                print(formatted)
        else:
            print(f"✗ JSON格式错误：{error}")
            sys.exit(1)
        return

    # 修复
    fixed_json, fixes = fixer.auto_fix(json_input, args.remove_whitespace)

    # 输出修复信息
    if fixes:
        print("修复操作：")
        for fix in fixes:
            print(f"  - {fix}")
        print()

    # 校验修复结果
    is_valid_after, _ = fixer.validate(fixed_json)
    if is_valid_after:
        print("✓ 修复成功")
    else:
        print("⚠ 修复后可能仍有问题")

    # 格式化输出
    if args.compress and is_valid_after:
        fixed_json, _ = fixer.compress(fixed_json)
    elif args.pretty and is_valid_after:
        fixed_json, _ = fixer.format_json(fixed_json)

    # 输出结果
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(fixed_json)
        print(f"已保存到 {args.output}")
    else:
        print("\n结果：")
        print(fixed_json)


if __name__ == '__main__':
    main()
