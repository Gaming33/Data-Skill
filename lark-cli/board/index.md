# 画板操作索引

## 工具总览

- `boardGetNodes`：读取画板节点
- `boardCreateNodes`：直接创建原始节点
- `boardCreateDiagram`：结构化创建流程图/架构图
- `boardInsertDiagram`：Mermaid/PlantUML 渲染成图
- `boardDownloadImage`：导出 PNG
- `boardDeleteNodes`：批量删除节点
- `boardDraw`：完全自定义绘制

## 推荐调用顺序

1. 新图优先 `boardCreateDiagram`（可先 `dryRun: true`）
2. 复杂原始结构用 `boardCreateNodes` / `boardDraw`
3. 写入后用 `boardGetNodes` 校验
4. 需要对外交付再 `boardDownloadImage`

## Mermaid/PlantUML 注意事项（实测）

- 从 `docImportMarkdown` 自动转画板时，可能出现 fallback（回退为代码块），并非 100% 成功。
- 需要稳定出图时，优先直接调用画板工具：
  - `boardInsertDiagram`：把 Mermaid/PlantUML 直接渲染到指定画板。
  - `boardCreateDiagram`：结构化组件方式生成流程图/架构图。
- 建议流程：先在文档插入/拿到画板，再用 `boardInsertDiagram` 渲染，最后 `boardGetNodes` 回读确认。

## 三级文档

- `references/layout.md`
- `references/schema.md`
- `references/style.md`
- `references/connectors.md`
