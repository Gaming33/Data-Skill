# Markdown 导入索引

从 Markdown 一次性创建飞书文档正文。支持 Mermaid/PlantUML 图表转画板、大表格自动拆分、公式、Callout 高亮块、图片自动上传。

## 工具总览

| 工具 | 用途 |
| --- | --- |
| `fileGetRootInfo` | 获取用户根目录 token，用于创建文档时指定目录 |
| `docCreate` | 在指定目录创建新文档，获取 documentId |
| `docImportMarkdown` | 将 Markdown 一次性导入文档正文，自动处理图表/图片/Callout/大表格 |

> 块级增量写入（append、insert、replace、delete）属于 **write** 域，见 `skills/feishu-cli/write/index.md`。

## 重要原则

> **禁止对已有文档全量覆盖。** 不要对有内容的文档调用 `docImportMarkdown`（不带 `parentBlockId`/`index`），会丢失已有评论、画板引用和用户编辑内容。

`docImportMarkdown` 只应用于**全新文档**。更新已有文档使用增量方式（见 write/index.md）。

## 推荐调用顺序

### 创建全新文档并导入 Markdown

1. `fileGetRootInfo` → 获取根目录 token
2. `docCreate` → 创建文档，获取 documentId
3. `docImportMarkdown` → 导入正文（Mermaid/图片/Callout 自动处理）

## 支持的 Markdown 语法

| 语法 | 转换结果 | 备注 |
| --- | --- | --- |
| `# 标题` ~ `###### 标题` | Heading1-9 | |
| 段落文本 | Text 块 | |
| `- 无序列表` / `1. 有序列表` | 无序/有序列表块 | 支持无限深度嵌套、混合嵌套 |
| `- [ ]` / `- [x]` | 任务列表 | |
| `` ```mermaid ``` `` | Board 画板 | 失败自动降级为代码块 |
| `` ```plantuml ``` `` / `` ```puml ``` `` | Board 画板 | 失败自动降级为代码块 |
| `> [!NOTE/WARNING/TIP/...]` | Callout 高亮块 | 共 6 种类型，见下表 |
| `$E=mc^2$` | 行内公式 | 支持一段中多个公式 |
| `$$formula$$` | 块级公式 | 降级为行内公式（API 限制） |
| `| 表格 |` | Table | 超 8 行或 9 列自动拆分 |
| `![](本地路径或URL)` | Image 块 | 自动上传，失败静默跳过 |
| `---` | 分割线 | |
| `` `code` `` / `` ```lang ``` `` | 行内代码 / 代码块 | |
| **粗体** / *斜体* / ~~删除线~~ | 对应文本样式 | |
| `<u>下划线</u>` | 下划线样式 | HTML 标签形式 |
| `[链接](url)` | Text 块内 Link 元素 | |

### Callout 高亮块

支持 6 种类型，内部可包含子块（段落、列表等）：

| 类型 | 背景色 | 用途 |
| --- | --- | --- |
| `NOTE` | 蓝色 | 提示信息 |
| `WARNING` | 红色 | 警告信息 |
| `TIP` | 黄色 | 技巧提示 |
| `CAUTION` | 橙色 | 警示注意 |
| `IMPORTANT` | 紫色 | 重要信息 |
| `SUCCESS` | 绿色 | 成功信息 |

> **仅支持以上 6 种。** 不支持 `INFO`（飞书不识别，降级为普通引用块）。

示例：

```markdown
> [!NOTE]
> 这是一个提示信息。
```

### 大表格自动拆分

- **行拆分**：超过 8 行时自动拆分，每个子表保留表头
- **列拆分**：超过 9 列时自动拆分，每个子表保留首列作为标识
- 属于正常行为，不影响内容完整性

## Mermaid 支持

支持 8 种图表类型（全部已验证）：

- ✅ flowchart（流程图，支持 subgraph 嵌套）
- ✅ sequenceDiagram（时序图）
- ✅ classDiagram（类图）
- ✅ stateDiagram-v2（状态图）
- ✅ erDiagram（ER 图）
- ✅ gantt（甘特图）
- ✅ pie（饼图）
- ✅ mindmap（思维导图）

### 已知限制

| 限制 | 说明 | 处理方式 |
| --- | --- | --- |
| `{}` 花括号 | 解析器将 `{text}` 识别为菱形节点 | 避免使用，否则自动降级为代码块 |
| `par...and...end` | 飞书解析器完全不支持并行语法 | 用 `Note over X: 并行执行` 替代 |
| 特殊字符标签 | 含 `()[]-->:` 等字符的节点标签 | 用双引号包裹：`A["finish()"]` |
| 渲染复杂度 | participant > 8 + 多层 alt 组合可能超限 | 保持 participant ≤ 8、alt 嵌套 ≤ 1 |
| 换行表示 | `\n` 不会被渲染为换行 | 改用 `<br/>` |

> 渲染失败自动降级为代码块，内容不丢失。

## PlantUML 限制

- ❌ 不允许行首缩进
- ❌ 不允许 `skinparam`、可见性标记（`+ - # ~`）
- 推荐优先用 Mermaid；PlantUML 仅用于 Mermaid 不支持的图类型（用例图、组件图等）

## 公式示例

```markdown
行内公式：爱因斯坦质能方程 $E = mc^2$ 是最著名的公式。

块级公式：
$$\int_{0}^{\infty} e^{-x^2} dx = \frac{\sqrt{\pi}}{2}$$
```

## 常见问题

| 现象 | 原因 | 解决方式 |
| --- | --- | --- |
| 图表降级为代码块 | Mermaid/PlantUML 语法不兼容飞书渲染引擎 | 参考上方限制调整语法 |
| 表格被拆分为多个 | 飞书 API 限制单表最多 9 行 / 9 列 | 正常行为，自动保留表头/首列 |
| 图片上传失败 | 网络不通或 URL 不可访问 | 失败图片自动创建占位块，不影响整体导入 |
| Callout 变成普通引用 | 使用了 `> [!INFO]` 等不支持的类型 | 仅使用 6 种支持的 Callout 类型 |

## 不支持的 HTML 扩展语法

以下 CLI 支持的 HTML 标签，MCP `docImportMarkdown` **不支持**：

| 标签 | 功能 | MCP 替代方案 |
| --- | --- | --- |
| `<grid columns="2">` | 分栏布局 | `docBatchCreateBlocks` + `blockType:"grid"` |
| `<callout type="...">` | Callout 块 | `> [!NOTE]` 等 Markdown 语法 |
| `<mention-user id="...">` | @用户 | MCP 暂不支持 |
| `<whiteboard>` | 空白画板 | `boardCreateDiagram` 单独创建 |
| `<sheet>` | 嵌入电子表格 | MCP 暂不支持嵌入 |
| `<bitable>` | 嵌入多维表格 | `docBatchCreateBlocks` + `blockType:"bitable"` |

## 三级文档

- `references/doc-import-markdown.md`：docImportMarkdown 完整参数说明
