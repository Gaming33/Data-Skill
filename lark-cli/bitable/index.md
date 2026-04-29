# 多维表格（Bitable）操作索引

## 工具总览

| 工具 | 用途 |
| --- | --- |
| `bitableCreateApp` | 创建新的多维表格应用（返回 appToken）。 |
| `bitableCreateTable` | 在多维表格中创建数据表，可自定义字段结构。 |
| `bitableDeleteTable` | 删除指定数据表。 |
| `bitableCreateField` | 在现有数据表新增字段（新增列）。 |
| `bitableUpdateField` | 按 fieldId 更新字段定义（如改列名/类型）。 |
| `bitableDeleteField` | 按 fieldId 删除字段（删除列）。 |
| `bitableGetFields` | 获取数据表字段列表，含字段类型、属性。 |
| `bitableCreateRecord` | 向数据表写入单条记录。 |
| `bitableSearchRecords` | 按视图/过滤条件/排序分页查询记录。 |
| `bitableUpdateRecord` | 按 recordId 更新单条记录的字段值。 |
| `bitableDeleteRecord` | 按 recordId 删除单条记录。 |

## 核心概念

| 概念 | 说明 |
| --- | --- |
| **appToken** | 多维表格唯一 ID，来自 `bitableCreateApp` 或 URL 中 `/base/` 后的字符串。 |
| **tableId** | 数据表 ID，来自 `bitableCreateTable` 返回或 `bitableGetFields` 中的 tableId。 |
| **recordId** | 记录 ID，来自 `bitableSearchRecords` 返回的 `record_id` 字段。 |
| **wikiUrlOrToken** | 可直接传飞书 wiki URL，工具自动解析 appToken，免手动提取。 |

> **bitable ≠ sheet**：`bitable*` 工具操作多维表格（Base），`sheet*` 工具操作电子表格（Sheets），两者是不同产品。

## 推荐调用顺序

### 新建表格并写入数据

1. `bitableCreateApp` → 获取 `appToken`
2. `bitableCreateTable` → 定义字段，获取 `tableId`
3. `bitableCreateRecord` → 逐条写入（或循环批量）
4. `bitableSearchRecords` → 验证写入结果

### 查询 / 更新已有表格

1. `bitableGetFields` → 确认字段名和 fieldId
2. 按需字段运维：`bitableCreateField` / `bitableUpdateField` / `bitableDeleteField`
3. `bitableSearchRecords` → 过滤定位目标记录，获取 `recordId`
4. `bitableUpdateRecord` → 按 recordId 更新字段值

## 现有表快速操作示例（新增 3 列 + 新增 10 行）

```bash
# 目标：在已有表新增 3 列（数字/复选框/日期）
feishu-cli bitableCreateField '{"appToken":"<appToken>","tableId":"<tableId>","field":{"field_name":"测试数字_20260410","type":2}}'
feishu-cli bitableCreateField '{"appToken":"<appToken>","tableId":"<tableId>","field":{"field_name":"测试完成_20260410","type":7}}'
feishu-cli bitableCreateField '{"appToken":"<appToken>","tableId":"<tableId>","field":{"field_name":"测试日期_20260410","type":5}}'
```

```bash
# 先查字段（拿 fieldId，供 update/delete 使用）
feishu-cli bitableGetFields '{"appToken":"<appToken>","tableId":"<tableId>","viewId":"<viewId>"}'
```

```bash
# 更新字段（示例：改列名，建议保留 type）
feishu-cli bitableUpdateField '{"appToken":"<appToken>","tableId":"<tableId>","fieldId":"<fieldId>","field":{"field_name":"测试数字_v2","type":2}}'
```

```bash
# 删除字段（示例）
feishu-cli bitableDeleteField '{"appToken":"<appToken>","tableId":"<tableId>","fieldId":"<fieldId>"}'
```

```bash
# 新增 10 行数据（示例 1 条，按 01..10 循环）
feishu-cli bitableCreateRecord '{"appToken":"<appToken>","tableId":"<tableId>","fields":{"文本":"批量测试_01","测试数字_20260410":10,"测试完成_20260410":false,"测试日期_20260410":1744243200000}}'
```

## 字段类型速查

| type | 中文名 | fields 中的写入格式 |
| --- | --- | --- |
| 1 | 多行文本 | `"文本内容"` |
| 2 | 数字 | `100`（数值，不要传字符串） |
| 3 | 单选 | `"选项A"` |
| 4 | 多选 | `["A", "B"]` |
| 5 | 日期 | `1770508800000`（13 位毫秒时间戳） |
| 7 | 复选框 | `true` |
| 11 | 人员 | `[{"id": "ou_xxx"}]` |
| 15 | 超链接 | `{"text": "名称", "link": "https://..."}` |

## 过滤条件结构（bitableSearchRecords filter 参数）

```json
{
  "conjunction": "and",
  "conditions": [
    {
      "field_name": "状态",
      "operator": "is",
      "value": ["进行中"]
    }
  ]
}
```

常用 operator：`is` / `isNot` / `contains` / `doesNotContain` / `isEmpty` / `isNotEmpty` / `isGreater` / `isLess`

## 注意事项

- **现有表已支持字段运维**：可直接使用 `bitableCreateField` / `bitableUpdateField` / `bitableDeleteField` 对现有表增删改列。
- **更新字段建议带 type**：`bitableUpdateField` 建议同时传 `field_name` 与 `type`，避免主列或特殊字段更新失败。
- **字段名即写入 key**：`bitableCreateRecord` 的 `fields` 对象以字段名为 key，与 fieldId 无关。
- **数值不传字符串**：数字类型字段写 `100` 而非 `"100"`，否则写入报错。
- **日期用毫秒时间戳**：日期类型必须是 13 位毫秒级时间戳。
- **分页查询**：`bitableSearchRecords` 默认每页 100 条，最大 500；有 `pageToken` 时继续传入翻页。
