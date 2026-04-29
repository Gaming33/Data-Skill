# 电子表格（Sheet）操作索引

## 工具总览

| 工具 | 用途 |
| --- | --- |
| `sheetGetInfo` | 获取表格基础信息（标题、所有者）。 |
| `sheetQuerySheets` | 列出所有工作表，获取 sheetId（读写前必须先调用）。 |
| `sheetGetValues` | 读取指定范围单元格数据（V2）。 |
| `sheetSetValues` | 写入指定范围单元格数据（V2）。 |
| `sheetBatchGetValues` | 一次读取多个范围，减少调用次数。 |
| `sheetBatchSetValues` | 一次写入多个范围，减少调用次数。 |
| `sheetGetRichText` | 读取富文本内容（V3，含链接/公式/样式）。 |
| `sheetSetRichText` | 写入富文本内容（V3，支持链接对象）。 |
| `sheetInsertDimension` | 插入行或列。 |
| `sheetDeleteDimension` | 删除行或列。 |
| `sheetMergeCells` | 合并单元格。 |
| `sheetUnmergeCells` | 拆分已合并的单元格。 |
| `sheetFindValues` | 按关键词或正则查找单元格位置。 |
| `sheetReplaceValues` | 查找并替换单元格内容。 |
| `docExport` | 一键导出为 xlsx / pdf / csv（自动轮询下载）。 |

## 核心概念

| 概念 | 说明 |
| --- | --- |
| **spreadsheetToken** | 表格唯一 ID，来自 URL 或 `sheetGetInfo`。可直接传完整 URL。 |
| **sheetId** | 工作表 ID（如 `0b4f38`），通过 `sheetQuerySheets` 获取。不是工作表名称。 |
| **range** | `<sheetId>!<起始>:<结束>`，如 `0b4f38!A1:C10`。`sheetGetRichText` 的 range 只含坐标部分（`A1:C10`），sheetId 单独传。 |

> **sheet ≠ bitable**：`sheet*` 工具操作电子表格，`bitable*` 操作多维表格（Base），两者是不同产品。

## 推荐调用顺序

### 读取数据
1. `sheetQuerySheets` → 获取 sheetId
2. `sheetGetValues` / `sheetBatchGetValues` → 读取数据

### 写入数据
1. `sheetQuerySheets` → 获取 sheetId
2. `sheetSetValues` / `sheetBatchSetValues` → 写入（覆盖）
3. 需要插入行时先 `sheetInsertDimension` 再写入

### 新建后整理结构
1. `sheetQuerySheets` → 获取 sheetId
2. 检查首行表头和实际使用列数
3. 如果新建表格或导入结果里带了不需要的默认空列，立即执行 `sheetDeleteDimension`
4. 再进行 `sheetSetValues` / `sheetBatchSetValues`

### 导出文件
- 直接用 `docExport`（自动完成创建任务→轮询→下载全流程）

## 常用操作示例

### 读取数据
```json
// sheetGetValues
{ "spreadsheetToken": "shtcnXXXX", "range": "0b4f38!A1:D20" }

// sheetBatchGetValues - 一次读多个范围
{ "spreadsheetToken": "shtcnXXXX", "ranges": ["0b4f38!A1:C5", "0b4f38!E1:G5"] }
```

### 写入数据
```json
// sheetSetValues
{
  "spreadsheetToken": "shtcnXXXX",
  "range": "0b4f38!A1:B3",
  "values": [["姓名", "年龄"], ["张三", 25], ["李四", 30]]
}
```

### 插入 / 删除行列
```json
// sheetInsertDimension - 在第3行前插入2行（0-based，左闭右开）
{
  "spreadsheetToken": "shtcnXXXX",
  "sheetId": "0b4f38",
  "majorDimension": "ROWS",
  "startIndex": 2,
  "endIndex": 4
}

// sheetDeleteDimension - 删除第2~4列
{
  "spreadsheetToken": "shtcnXXXX",
  "sheetId": "0b4f38",
  "majorDimension": "COLUMNS",
  "startIndex": 1,
  "endIndex": 4
}
```

```json
// 新建表格后如果只需要 A~C 三列，可删除后续默认空列
{
  "spreadsheetToken": "shtcnXXXX",
  "sheetId": "0b4f38",
  "majorDimension": "COLUMNS",
  "startIndex": 3,
  "endIndex": 20
}
```

说明：
- `startIndex` / `endIndex` 都是 0-based，左闭右开。
- 上例会保留 A、B、C 三列，删除第 4 列到第 20 列。
- 如果用户不需要默认空列，建议尽早删掉，后续读写范围会更干净。

### 查找 / 替换
```json
// sheetFindValues - 在 A1:Z100 范围内查找"待处理"
{
  "spreadsheetToken": "shtcnXXXX",
  "sheetId": "0b4f38",
  "find": "待处理",
  "findCondition": { "range": "A1:Z100" }
}

// sheetReplaceValues
{
  "spreadsheetToken": "shtcnXXXX",
  "sheetId": "0b4f38",
  "find": "待处理",
  "replacement": "进行中",
  "findCondition": { "range": "A1:Z100" }
}
```

### 合并单元格
```json
// sheetMergeCells - 合并 A1:C1 整行
{ "spreadsheetToken": "shtcnXXXX", "range": "0b4f38!A1:C1", "mergeType": "MERGE_ALL" }
```

mergeType：`MERGE_ALL`（全合并）/ `MERGE_ROWS`（按行）/ `MERGE_COLUMNS`（按列）

### 导出为 xlsx / csv
```json
// docExport - 导出 xlsx（一键完成）
{ "docToken": "shtcnXXXX", "docType": "sheet", "fileExtension": "xlsx" }

// 导出 csv（需指定 subId = sheetId）
{ "docToken": "shtcnXXXX", "docType": "sheet", "fileExtension": "csv", "subId": "0b4f38" }
```

## 富文本读写（V3）

`sheetGetRichText` / `sheetSetRichText` 支持链接、公式等复合内容。

- **range 格式不同**：V3 的 range 只传坐标部分（`A1:C10`），sheetId 单独传参
- `sheetSetRichText` 的 values 是三维数组：`values[行][列]` 为 CellValue 对象，支持 `text`/`link`/`formula`/`mentionUser` 类型

## 文件管理（基础）

| 工具 | 用途 |
| --- | --- |
| `fileGetRootInfo` | 获取云空间根目录 token，用于后续创建文件夹或文档。 |
| `fileList` | 列出指定文件夹下的文件和子文件夹。 |
| `fileCreateFolder` | 在指定文件夹下创建新文件夹。 |

> 注意：MCP 目前不支持文件移动、复制、删除、下载和上传（普通文件），如需这些操作请使用 feishu-cli CLI 工具。

## 注意事项

- **`sheetFindValues` / `sheetReplaceValues` 的 `range` 必填**：不传 `findCondition.range` 会报参数校验失败。
- **单次写入上限**：5000 个单元格，单元格内容最大 50000 字符。
- **V3 批量写入上限**：单次最多 10 个范围。
- **sheetId ≠ 工作表名称**：sheetId 是内部 ID（如 `0b4f38`），工作表标签名是 title，两者不可混用。
- **新建表格常会带默认空列**：如果业务只需要固定列数，优先用 `sheetDeleteDimension` 清理，再开始写数据。
- **优先用最小必要 range**：例如只写 `A1:C20`，不要默认写整列或超大范围，否则回读和替换时更容易误伤空白区域。
