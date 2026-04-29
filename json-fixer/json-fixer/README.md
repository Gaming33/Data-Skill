# JSON 格式校验和自动修复工具

支持 JSON 格式校验、自动修复常见错误，包括：
- **补全符号**：自动补全缺失的括号 `}`、`]`
- **删除多余符号**：删除多余的闭括号、尾随逗号、连续逗号
- **修复键名引号**：为缺少引号的键名添加双引号
- **修复缺失逗号**：在 `"value""key"` 之间添加逗号
- **去除空格换行**：可选去除字符串外部的空格和换行符
- **美化输出**：格式化 JSON 输出
- **压缩输出**：输出为单行

## 使用方法

### 命令行模式

```bash
# 校验 JSON 文件
python3 json_fixer.py input.json

# 自动修复 JSON 文件
python3 json_fixer.py input.json -f

# 修复并美化输出
python3 json_fixer.py input.json -f -p

# 修复并压缩为单行
python3 json_fixer.py input.json -f -c

# 修复并去除空格换行
python3 json_fixer.py input.json -f -w

# 修复后保存到指定文件
python3 json_fixer.py input.json -f -o output.json

# 从标准输入读取
echo '{"name": "test"' | python3 json_fixer.py -f -c
```

### 交互模式

```bash
python3 json_fixer.py -i
```

然后粘贴 JSON 内容，输入空行结束。

### 作为模块使用

```python
from json_fixer import JSONFixer

fixer = JSONFixer()

# 校验
is_valid, error = fixer.validate('{"name": "test"')

# 自动修复
fixed, fixes = fixer.auto_fix('{"name": "test"', remove_ws=False)
print(f"修复后: {fixed}")
print(f"修复操作: {fixes}")

# 美化输出
formatted, success = fixer.format_json(fixed)

# 压缩为单行
compressed, success = fixer.compress(fixed)
```

## 支持的修复类型

| 问题类型 | 示例输入 | 修复后 |
|---------|---------|-------|
| 缺少闭括号 | `{"a": [1, 2` | `{"a": [1, 2]}` |
| 多余闭括号 | `{"a": 1}}` | `{"a": 1}` |
| 尾随逗号 | `{"a": [1,],}` | `{"a": [1]}` |
| 连续逗号 | `{"a": 1,,2}` | `{"a": 1,2}` |
| 键名缺少引号 | `{name: "test"}` | `{"name": "test"}` |
| 缺少逗号 | `"value""key"` | `"value","key"` |
| 空格换行 | `{ "a": 1 }` | `{"a":1}` |

## 命令行参数

| 参数 | 说明 |
|-----|------|
| `file` | JSON 文件路径 |
| `-f, --fix` | 自动修复 |
| `-w, --remove-whitespace` | 去除空格和换行符 |
| `-o, --output` | 输出文件路径 |
| `-p, --pretty` | 美化输出 |
| `-c, --compress` | 压缩为单行输出 |
| `-i, --interactive` | 交互模式 |
