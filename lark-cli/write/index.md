# 文档写入 / 块级编辑索引

对已有飞书文档进行增量写入和块级编辑：追加内容、在指定位置插入块、局部替换文本、删除块、上传图片。

## 工具总览

| 工具 | 用途 |
| --- | --- |
| `docBatchCreateBlocks` | 按块批量写入内容，支持追加、在指定位置插入、程序化构建。 |
| `docUpdateBlockText` | 按 blockId 局部更新指定块的文本内容，避免整篇重写。 |
| `docCreateTable` | 在文档中创建表格块，支持自定义行列和单元格内容。 |
| `docUploadImage` | 上传本地或远程图片并绑定到文档图片块。 |
| `docDeleteBlocks` | 删除指定父块下的一批子块（按索引范围，左闭右开）。 |

> 首次将 Markdown 全量写入全新文档属于 **import** 域，见 `skills/feishu-cli/import/index.md`。

## 重要原则

> **禁止对已有文档全量覆盖**。更新已有文档必须用本节工具进行增量操作，不得调用 `docImportMarkdown` 全量替换。

## 操作模式决策

| 意图 | 做法 |
| --- | --- |
| 末尾追加内容 | `docGetBlocks` 获取 children 数量 → `docBatchCreateBlocks` index=末尾 |
| 在目标块之前插入 | `docGetBlocks` 获取目标块 index → `docBatchCreateBlocks` index=目标index |
| 在目标块之后插入 | `docGetBlocks` 获取目标块 index → `docBatchCreateBlocks` index=目标index+1 |
| 替换/修改某块文本 | `docGetBlocks` 找到 blockId → `docUpdateBlockText` |
| 全文查找替换所有匹配 | `docGetBlocks` 遍历找到所有目标 blockId → 循环 `docUpdateBlockText` |
| 插入图片 | `docBatchCreateBlocks` 创建空图片块 → `docUploadImage` 绑定 |
| 删除某块内容 | `docGetBlocks` 确认 parentBlockId 和索引范围 → `docDeleteBlocks` |

## 推荐调用顺序

### 向已有文档追加内容

1. `docGetBlocks` → 获取文档块结构，确认末尾 index
2. `docBatchCreateBlocks` → 在末尾插入新块

### 局部替换某块文本

1. `docGetBlocks` → 找到目标 blockId
2. `docUpdateBlockText` → 更新指定块文本

### 删除某范围块

1. `docGetBlocks` → 确认 parentBlockId 及目标子块的 startIndex/endIndex
2. `docDeleteBlocks` → 删除（左闭右开，不可撤销）

### 插入图片

1. `docBatchCreateBlocks` → 创建空图片块，获取 blockId
2. `docUploadImage` → 上传图片并绑定到该 blockId

## 复杂场景规则（实测结论）

| 场景 | 结论 | 推荐做法 |
| --- | --- | --- |
| Markdown 表格内图片 | 不稳定，常出现单元格为空或图片漂移到表格外 | 用原生链路：`docCreateTable` 创建图片占位 → `docUploadImage` 绑定到返回的 `blockId` |
| Markdown 表格内 `> [!NOTE]` | 不会转成 callout，只会当普通文本 | 若必须高亮，改为表格外创建 callout，或在单元格使用普通文本标记 |
| Mermaid 围栏导入 / 文本绘图 | `blockType:"mermaid"` 创建的是**文本绘图**（block_type:40），不是画板（43）；若需画板用 `boardInsertDiagram` | 内嵌流程图用 `blockType:"mermaid"`，独立画板用 `boardCreateDiagram` |
| 超长复杂 Markdown（含 ``` 代码围栏） | 直接命令行 JSON 容易被 shell 转义破坏 | 使用 `--args-file` 调用，避免内容被命令行解释 |

## 建议流程（复杂文档）

1. 用 `docImportMarkdown --args-file` 导入主体结构（标题、段落、列表、普通表格、公式）。
2. 对关键复杂区块用原生工具补齐：  
`docCreateTable` 创建结构化单元格（含代码/公式/图片占位）。
3. 对图片做二次绑定：  
`docUploadImage` 按 blockId 精确上传。
4. 用 `docGetBlocks` 回读 block_type 与关键字段，做最终验收。

## 三级文档

- `write/references/doc-mermaid-codeChart.md`：文本绘图（block_type:40）创建指南，含底层 add_ons 结构与 Mermaid 限制
- **分栏块注意**：`blockType:"grid"` 对应 block_type:**24**（分栏），不是 30（电子表格）
