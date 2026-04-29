# 文档读取 / 导出索引

## 工具总览

- `docGetInfo`：读取文档元信息
- `docGetBlocks`：读取文档块结构
- `docGetMarkdown`：导出 Markdown（支持 `token/inline/local` 图片模式）
- `docGetComments`：读取评论
- `docSearch`：按关键词检索文档

## 推荐调用顺序

1. `docGetInfo` 先确认文档可访问
2. `docGetMarkdown` 导出内容
3. 需要结构化分析时再用 `docGetBlocks`

## 三级文档

- `references/doc-get-markdown.md`
