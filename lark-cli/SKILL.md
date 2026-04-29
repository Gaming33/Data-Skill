---
name: feishu-cli
version: 1.0.4
description: 需要处理飞书/Lark 相关内容时使用：包括飞书文档读取、文档块与评论获取、Markdown 导出、已有文档的块级写入与图片上传、Markdown 导入新文档、画板内容生成与布局调整、电子表格操作、多维表格（bitable）处理，以及会议检索、妙记和会议纪要获取。适用于用户提到“飞书文档”“Lark 文档”“画板”“电子表格”“多维表格”“bitable”“sheet”“会议纪要”“妙记”等场景。
author: take
---

# Feishu CLI

一个技能覆盖文档读取、文档写入、Markdown 导入、画板操作。按任务域渐进调用，不需要再安装多个 Feishu 子技能。

## 安装

首次使用前先完成 CLI 安装：

```bash
npm config set registry https://npm.poizon.com && npm i -g @du/sns-lark-mcp@latest
```

安装完成后，再执行：

```bash
feishu-cli auth init
feishu-cli auth show
```

## 执行规范（给用户与 AI）

- 本 skill 面向「用户手工执行」和「AI 代执行」两种场景，命令规范一致。
- 所有调用都使用 CLI 形式，不使用 MCP 参数块写法。
- 统一格式：`feishu-cli <toolName> '<jsonArgs>'`
- 执行前先确认认证状态：`feishu-cli auth show`

## 1级索引：统一入口与调用约定

```bash
feishu-cli auth init
feishu-cli auth show
```

```bash
feishu-cli <toolName> '<jsonArgs>'
```

说明：
- `auth init` 只做一次，会把 token 持久化到本地配置。
- 后续统一用 `feishu-cli <toolName> '<jsonArgs>'` 调用。

## 2级索引：按能力域进入子目录

### 文档获取 / 解析 / 检索 / 导出

覆盖能力（不止读取）：
- 文档基础信息获取（标题、URL、权限可访问性）
- 文档块结构读取（用于结构化分析与定位）
- 评论读取（协作审阅场景）
- 文档检索（按关键词搜索）
- Markdown 导出（含图片模式控制：token/inline/local）

代表工具：

| 工具 | 用途 |
| --- | --- |
| `docGetInfo` | 获取文档元信息与访问可用性，作为读取前校验。 |
| `docGetBlocks` | 读取块结构，用于定位段落和结构化处理。 |
| `docGetComments` | 获取评论内容，支持审阅与协作场景。 |
| `docSearch` | 按关键词搜索文档或内容片段。 |
| `docGetMarkdown` | 导出 Markdown，并可控制图片输出模式。 |

查看：
- `skills/feishu-cli/read/index.md`

### Markdown 导入

将 Markdown 一次性转换为飞书文档正文，支持图表转画板、图片上传、Callout、大表格拆分。**仅用于全新文档**。

覆盖能力：
- 获取目录上下文（根目录 token）
- 创建文档
- 从 Markdown 一次性导入正文（含图表转画板、图片上传、Callout、大表格拆分）

代表工具：

| 工具 | 用途 |
| --- | --- |
| `fileGetRootInfo` | 获取用户根目录 token，用于后续创建文档。 |
| `docCreate` | 在指定目录创建新文档。 |
| `docImportMarkdown` | 将 Markdown 一次性导入文档正文。 |

查看：
- `skills/feishu-cli/import/index.md`

### 文档写入 / 块级编辑

对已有文档进行增量写入：追加、插入、替换、删除块、上传图片。**禁止全量覆盖已有文档**。

覆盖能力：
- 按块批量写入与指定位置插入
- 局部更新指定块文本
- 创建表格块
- 图片上传并绑定内容块
- 删除指定范围块

代表工具：

| 工具 | 用途 |
| --- | --- |
| `docBatchCreateBlocks` | 按块批量写入内容，支持追加和指定位置插入。 |
| `docUpdateBlockText` | 局部更新指定块文本，避免整篇重写。 |
| `docCreateTable` | 在文档中创建表格块。 |
| `docUploadImage` | 上传图片资源，供文档块引用。 |
| `docDeleteBlocks` | 删除指定父块下的一批子块（按索引范围）。 |

查看：
- `skills/feishu-cli/write/index.md`

### 画板绘制 / 结构化生成 / 节点管理 / 导出

覆盖能力：
- 结构化生成流程图/架构图（自动布局、连线、样式）
- 原始节点级绘制与高级自定义
- Mermaid/PlantUML 渲染导入
- 节点读取、校验、批量删除
- 画板导出为图片

代表工具：

| 工具 | 用途 |
| --- | --- |
| `boardCreateDiagram` | 结构化生成流程图/架构图（自动布局与连线）。 |
| `boardCreateNodes` | 直接创建原始节点，精细控制字段。 |
| `boardDraw` | 使用低层绘制能力，处理高度自定义场景。 |
| `boardInsertDiagram` | 把 Mermaid/PlantUML 代码渲染为图表。 |
| `boardGetNodes` | 读取当前画板节点，用于校验与回读。 |
| `boardDeleteNodes` | 按 ID 批量删除画板节点。 |
| `boardDownloadImage` | 将画板导出为图片文件。 |

查看：
- `skills/feishu-cli/board/index.md`

### 视频会议与妙记检索 / 纪要与素材导出

覆盖能力：
- 按时间范围、会议状态、会议号搜索历史会议
- 通过会议 ID 获取会议详情（用于定位会议上下文）
- 通过 minute token 获取妙记基础信息
- 导出妙记逐字稿（txt/srt）
- 下载妙记音视频文件到本地

代表工具：

| 工具 | 用途 |
| --- | --- |
| `vcSearchMeetings` | 搜索历史会议记录，支持分页和多维过滤。 |
| `vcGetMeetingNotes` | 获取会议详情或妙记详情（`meetingId` / `minuteToken` 二选一）。 |
| `minutesGetInfo` | 读取妙记元信息（标题、时长、创建者等）。 |
| `minutesExportTranscript` | 导出妙记逐字稿文本（txt/srt）。 |
| `minutesDownloadMedia` | 下载妙记音视频文件到本地。 |

查看：
- `skills/feishu-cli/meetings/index.md`

### 多维表格（Bitable）创建 / 数据表管理 / 记录增删改查

覆盖能力：
- 创建多维表格应用并自定义初始字段
- 创建、删除数据表
- 字段新增、字段更新、字段删除
- 获取字段列表（含字段类型与属性）
- 写入、查询（过滤/排序/分页）、更新、删除记录

代表工具：

| 工具 | 用途 |
| --- | --- |
| `bitableCreateApp` | 创建新的多维表格应用，返回 appToken。 |
| `bitableCreateTable` | 在多维表格中创建数据表，支持自定义字段结构。 |
| `bitableCreateField` | 在现有数据表新增字段（新增列）。 |
| `bitableUpdateField` | 按 fieldId 更新字段定义（如改列名/类型）。 |
| `bitableDeleteField` | 按 fieldId 删除字段（删除列）。 |
| `bitableGetFields` | 获取数据表字段列表，用于确认字段名和类型。 |
| `bitableCreateRecord` | 向数据表写入单条记录。 |
| `bitableSearchRecords` | 按过滤条件/排序/视图分页查询记录。 |
| `bitableUpdateRecord` | 按 recordId 更新单条记录。 |
| `bitableDeleteRecord` | 按 recordId 删除单条记录。 |

查看：
- `skills/feishu-cli/bitable/index.md`

### 电子表格（Sheet）读写 / 行列操作 / 查找替换 / 导出

覆盖能力：
- 获取表格信息和工作表列表
- 单范围 / 批量读写单元格（V2 二维数组）
- 富文本读写（V3，含链接/公式）
- 插入、删除行列
- 合并、拆分单元格
- 查找与替换
- 导出为 xlsx / csv
- 基础文件夹管理（列出、创建）

推荐约定：
- 任何读写前都先 `sheetQuerySheets`，不要凭工作表名称猜 `sheetId`。
- 新建或导入后的工作表如果带了不需要的空列，直接用 `sheetDeleteDimension` 删除多余列，避免保留“看起来没用但会影响读取范围”的默认列。
- 批量写入时优先让 `range` 精确覆盖实际数据区域，不要默认写到整列或超大范围。
- 如果用户只需要二维表数据，优先用 V2 的 `sheetGetValues` / `sheetSetValues`；只有需要链接、公式、富文本样式时才切到 V3。

代表工具：

| 工具 | 用途 |
| --- | --- |
| `sheetGetInfo` | 获取表格基础信息（标题、所有者）。 |
| `sheetQuerySheets` | 列出所有工作表，获取 sheetId（读写前必须先调用）。 |
| `sheetGetValues` | 读取指定范围单元格数据。 |
| `sheetSetValues` | 写入指定范围单元格数据。 |
| `sheetBatchGetValues` | 一次读取多个范围。 |
| `sheetBatchSetValues` | 一次写入多个范围。 |
| `sheetInsertDimension` | 插入行或列。 |
| `sheetDeleteDimension` | 删除不需要的行或列，适合清理默认空列。 |
| `sheetFindValues` | 按关键词查找单元格位置（range 必填）。 |
| `sheetReplaceValues` | 在指定范围内查找并替换单元格内容。 |
| `sheetGetRichText` | 读取富文本单元格内容（V3）。 |
| `sheetSetRichText` | 写入富文本单元格内容（V3）。 |
| `sheetMergeCells` | 合并指定范围单元格。 |
| `sheetUnmergeCells` | 拆分已合并单元格。 |
| `docExport` | 一键导出表格为 xlsx / csv。 |

查看：
- `skills/feishu-cli/sheet/index.md`

## 3级索引：工具细节 / 规则 / 参数

在二级分类文档里继续进入 `references/`：
- `read/references/*`：导出参数、图片模式、格式映射
- `import/references/*`：Markdown 导入、图表/图片/Callout/大表格处理
- `write/index.md`：块级写入决策、增量操作调用顺序、各工具使用场景
- `board/references/*`：布局、字段白名单、样式、连接线
- `meetings/references/*`：会议检索参数、meetingId/minuteToken 用法、纪要导出与音视频下载
- `bitable/index.md`：多维表格工具总览、字段类型速查、过滤条件结构、注意事项
- `sheet/index.md`：电子表格工具总览、range 格式、V2/V3 读写、行列操作、导出

## 快速示例

```bash
# 画板：结构化生成流程图
feishu-cli boardCreateDiagram '{"whiteboardId":"wb_xxx","components":[{"id":"n1","label":"Start"}],"connections":[]}'

# 多维表格：创建应用 → 搜索记录
feishu-cli bitableCreateApp '{"name":"项目管理"}'
feishu-cli bitableSearchRecords '{"appToken":"xxx","tableId":"tbl_xxx","filter":{"conjunction":"and","conditions":[{"field_name":"状态","operator":"is","value":["进行中"]}]}}'
```
