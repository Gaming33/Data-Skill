# docImportMarkdown 参考

## 参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `documentId` | string | 条件必填 | 已有文档 ID 或链接 |
| `documentTitle` | string | 条件必填 | 新建文档标题（与 `folderToken` 配对） |
| `folderToken` | string | 条件必填 | 新建文档所在目录 |
| `content` | string | 是 | Markdown 原文 |
| `parentBlockId` | string | 否 | 插入父块 |
| `index` | number | 否 | 插入位置索引 |

## 行为说明

- Mermaid/PlantUML 自动转图，失败自动降级为代码块
- 本地或远程图片自动上传，失败跳过不中断
- GitHub 风格 `> [!NOTE]` Callout 自动映射
- 大表格自动按列/行拆分，避免超限

## CLI 示例

```bash
feishu-cli docImportMarkdown '{"documentId":"doxcnXXXXXXXXXX","content":"# 标题\n\n正文内容"}'
```
