# docGetMarkdown 参考

## 参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `documentId` | string | 是 | - | 文档 ID 或完整飞书链接（支持 docx/wiki） |
| `imageMode` | enum | 否 | `token` | `token` / `inline` / `local` |
| `imageOutputDir` | string | 否 | `images` | 仅 `imageMode=local` 生效 |

## 支持格式

- 文档链接：`https://poizon.feishu.cn/docx/doxcnXXXXXXXXXX`
- 知识库链接：`https://poizon.feishu.cn/wiki/wikicnXXXXXXXXXX`
- 文档 ID：`doxcnXXXXXXXXXX`
- Wiki Token：`wikicnXXXXXXXXXX`

## 图片模式

- `token`：最快，不下载图片
- `inline`：base64 内嵌，单文件自包含
- `local`：下载到本地目录并改写 Markdown 引用

## CLI 示例

```bash
feishu-cli docGetMarkdown '{"documentId":"doxcnXXXXXXXXXX","imageMode":"token"}'
```
