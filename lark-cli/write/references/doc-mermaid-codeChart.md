# 文本绘图 (codeChart) 创建指南

## 核心概念

飞书「文本绘图」= **文档小组件 Block** = `block_type: 40`

> **常见错误**：`block_type: 43` 是**画板**（whiteboard），与文本绘图是完全不同的块类型。

| 块 | block_type | 用途 |
|---|---|---|
| 文本绘图 / 流程图 | **40** | 内嵌 Mermaid 图，支持 codeChart 视图 |
| 画板 | 43 | 空白交互式画板，用于手绘 / 结构化节点图 |

---

## 创建文本绘图：`docBatchCreateBlocks`

用 `blockType:"mermaid"` 即可，CLI 内部会将其映射到 block_type:40。

```bash
feishu-cli docBatchCreateBlocks '{
  "documentId": "<文档ID或URL>",
  "parentBlockId": "<父块ID，通常为文档ID>",
  "index": 0,
  "blocks": [
    {
      "blockType": "mermaid",
      "options": {
        "mermaid": {
          "code": "flowchart LR\n  A[开始] --> B[处理]\n  B --> C[结束]"
        }
      }
    }
  ]
}'
```

### 参数说明

| 参数 | 值 | 说明 |
|---|---|---|
| `blockType` | `"mermaid"` | 固定值，映射到 block_type:40 |
| `options.mermaid.code` | Mermaid 代码字符串 | 支持 flowchart/sequenceDiagram 等类型 |
| `index` | 整数 | 插入位置；追加到末尾需先用 `docGetBlocks` 获取子块数量 |

---

## 底层结构（参考）

`blockType:"mermaid"` 实际生成的块结构：

```json
{
  "block_type": 40,
  "add_ons": {
    "component_id": "",
    "component_type_id": "blk_631fefbbae02400430b8f9f4",
    "record": "{\"data\":\"flowchart LR\\n  A --> B\",\"theme\":\"default\",\"view\":\"codeChart\"}"
  }
}
```

关键字段：
- `component_type_id`: `"blk_631fefbbae02400430b8f9f4"` — 固定值，标识文本绘图组件类型
- `record.data`: Mermaid 代码
- `record.view`: `"codeChart"` — 固定值
- `record.theme`: `"default"` — 固定值

---

## index 参数注意事项

- `index` 不能超出父块的子块数量，否则返回错误 `1770001`
- 若不知道末尾 index，用 `index:0` 插入到文档开头，或先调 `docGetBlocks` 获取当前子块数量
- `docGetBlocks` 在大文档时输出可能超过 233KB 导致截断，此时可直接用 `index:0`

---

## Mermaid 语法限制

- ❌ 禁止节点标签使用 `{}` 花括号（如 `A{判断}` → 解析失败）
- ❌ 禁止 `par ... and ... end` 语法
- ❌ 不要用 `\n` 表示换行，改用 `<br/>`
- ✅ 节点标签含 `()[]-->:` 等特殊字符时用双引号包裹：`A["finish()"]`
- ✅ 支持类型：`flowchart`、`sequenceDiagram`、`classDiagram`、`stateDiagram-v2`、`erDiagram`、`gantt`、`pie`、`mindmap`

---

## 何时用文本绘图 vs 画板

| 场景 | 推荐 |
|---|---|
| 需要在文档段落中内嵌流程图/时序图 | **文本绘图** (`blockType:"mermaid"`) |
| 需要独立的可交互绘图区域（节点拖拽等） | **画板** (`boardCreateDiagram`) |
| Markdown 中的 ` ```mermaid ``` ` 代码围栏 | `docImportMarkdown` 自动转为文本绘图 |
