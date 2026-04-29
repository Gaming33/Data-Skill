---
name: json-fixer
description: JSON格式校验和自动修复工具，支持补全符号、删除多余符号、修复键名引号、去除空格换行。当用户说"修复JSON"、"校验JSON"、"JSON格式错误"、"JSON解析失败"时触发。
分类: general
用户可调用: true
---

# JSON格式校验和自动修复工具

## 概述

此skill用于：
1. 校验JSON格式是否正确
2. 自动修复常见的JSON格式错误
3. 支持美化输出或压缩为单行

## 触发条件

当用户输入类似以下命令时触发：
- "修复JSON"
- "校验JSON"
- "JSON格式错误"
- "帮我修复这个JSON"
- "JSON解析失败"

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

## 使用方法

### 命令行模式

```bash
# 校验JSON
python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py input.json

# 自动修复
python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py input.json -f

# 修复 + 美化输出
python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py input.json -f -p

# 修复 + 压缩为单行
python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py input.json -f -c

# 从标准输入读取
echo '{"name": "test"' | python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py -f -c
```

### 命令行参数

| 参数 | 说明 |
|-----|------|
| `file` | JSON文件路径 |
| `-f, --fix` | 自动修复 |
| `-w, --remove-whitespace` | 去除空格和换行符 |
| `-o, --output` | 输出文件路径 |
| `-p, --pretty` | 美化输出（格式化缩进） |
| `-c, --compress` | 压缩为单行输出 |
| `-i, --interactive` | 交互模式 |

## 执行流程

### 步骤1：读取JSON输入

从文件或标准输入读取JSON字符串。

### 步骤2：校验格式

使用Python标准库json模块校验格式，捕获JSONDecodeError错误。

### 步骤3：自动修复

按顺序执行以下修复操作：
1. 去除空格和换行符（可选）
2. 修复键名引号
3. 修复转义序列
4. 修复缺失的逗号
5. 移除尾随逗号和连续逗号
6. 修复括号匹配

### 步骤4：输出结果

根据参数选择输出格式：
- 默认：保持原格式
- `-p`：美化输出（带缩进）
- `-c`：压缩为单行

## 示例

### 修复缺少逗号的JSON

输入：
```json
{"2435":"值1""12440":"值2"}
```

命令：
```bash
echo '{"2435":"值1""12440":"值2"}' | python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py -f -c
```

输出：
```json
{"2435":"值1","12440":"值2"}
```

### 修复并美化输出

输入：
```json
{name:"test",data:[1,2,3
```

命令：
```bash
echo '{name:"test",data:[1,2,3' | python3 /opt/apps/claude-data/users/o_huzhao/skills/json-fixer/json_fixer.py -f -p
```

输出：
```json
{
  "name": "test",
  "data": [
    1,
    2,
    3
  ]
}
```
