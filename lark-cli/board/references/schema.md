# 画板节点 Schema 参考

各节点类型的安全字段白名单。必须严格遵守，否则触发错误 2890002。

---

## 错误 2890002

**含义：** 飞书画板 API（`POST /board/v1/whiteboards/:id/nodes`）收到的节点对象包含未识别的字段。

**表现：** API 返回 `{"code": 2890002}`，无额外说明。整批请求失败——所有节点均不会被创建。

**修复：** 移除节点对象中不在该类型白名单内的所有字段（见下方各节）。检查批次中的每个节点。

**常见触发原因：**

| 发送的字段 | 失败原因 |
|-----------|---------|
| `name` | 不在 API 规范中——显示文本请用 `text.text` |
| `label` | 不在 API 规范中——请用 `text.text` |
| `title` | 不在 API 规范中——请用 `text.text` |
| `isBackground` | MCP 辅助字段——`buildDiagramNodes` 发送前会自动去除 |
| `group` | MCP 辅助字段——`buildDiagramNodes` 发送前会自动去除 |
| `layer` | MCP 辅助字段——`buildDiagramNodes` 发送前会自动去除 |
| `parentId` | MCP 辅助字段——`buildDiagramNodes` 发送前会自动去除 |
| `kind` | MCP 辅助字段——映射到 `composite_shape.type` |
| 自定义元数据 | 任何不在白名单中的任意键 |

**使用 `boardCreateDiagram` 时：** 这些 MCP 辅助字段可以安全地在 `components[]` 中使用——工具会在内部自动去除。直接调用 `boardCreateNodes` 时不能传递这些字段。

---

## 各节点类型安全字段

### composite_shape（复合形状）

用于矩形、圆柱体、云形、菱形和背景分区。

```
{
  type:             "composite_shape"   // 必填
  x:                number              // 必填——左边缘（像素）
  y:                number              // 必填——上边缘（像素）
  width:            number              // 必填——节点宽度
  height:           number              // 必填——节点高度
  z_index:          number              // 必填——见下方 z_index 层级
  composite_shape:  { type: string }   // 必填——形状类型（rect、cylinder、cloud、diamond 等）
  text: {                               // 可选——显示文本块
    text:             string
    font_size:        number
    font_weight:      "normal" | "bold"
    horizontal_align: "left" | "center" | "right"
    vertical_align:   "top" | "center" | "bottom"
  }
  style: {                              // 可选——视觉样式
    fill_color:    string               // 十六进制颜色，如 "#E8F3FF"
    fill_opacity:  number               // 0–100；背景节点必须 <= 25
    border_style:  "solid" | "dash" | "none"
    border_color:  string               // 十六进制颜色
  }
}
```

**禁止包含：** `name`、`label`、`title`、`id`（API 内部分配自己的 ID；但 `boardCreateDiagram` 在发送前会将 `id` 用作引用锚点）。

---

### connector（连接线）

用于节点间的箭头/连线。

```
{
  type:      "connector"   // 必填
  z_index:   number        // 必填——使用 50
  connector: {
    shape:   "straight" | "curve"   // 必填
    start: {
      attached_object: {
        id:      string   // 源形状节点的 ID
        snap_to: string   // "top" | "bottom" | "left" | "right" | "auto"
      }
    }
    end: {
      attached_object: {
        id:      string   // 目标形状节点的 ID
        snap_to: string
      }
      arrow_style: string  // 所有可用值见 connectors.md；默认："line_arrow"
    }
  }
  style: { ... }           // 可选——与 composite_shape 样式结构相同
}
```

**禁止包含：** `x`、`y`——连接线位置由 `attached_object` 引用决定。

**禁止包含：** 连接线节点上的 `width`、`height`（可选；省略则使用默认值）。

---

### text_shape（文本形状）

用于独立文本标签（无边框或填充）。

```
{
  type:    "text_shape"   // 必填
  x:       number         // 必填
  y:       number         // 必填
  width:   number         // 必填
  height:  number         // 必填
  z_index: number         // 必填——文本标签使用 15–20
  text: {
    text:             string
    font_size:        number
    font_weight:      "normal" | "bold"
    horizontal_align: "left" | "center" | "right"
    vertical_align:   "top" | "center" | "bottom"
  }
}
```

**禁止包含：** text_shape 节点上的 `style`、`composite_shape`。

---

### 背景分区（特殊 composite_shape）

字段与 `composite_shape` 相同，但有强制约束：

- `z_index` 必须为 0 或 1（不能是 10——必须渲染在普通形状后面）
- `style.fill_opacity` 必须 <= 25（超过 25 的值会被 API 拒绝或显示异常）
- 推荐：`border_style: "dash"` 以在视觉上与前景节点区分

```json
{
  "type": "composite_shape",
  "x": 60, "y": 60, "width": 700, "height": 500,
  "z_index": 1,
  "composite_shape": { "type": "rect" },
  "style": {
    "fill_color": "#F5F3FF",
    "fill_opacity": 20,
    "border_style": "dash",
    "border_color": "#7C3AED"
  },
  "text": {
    "text": "模块 A",
    "font_size": 12,
    "font_weight": "bold",
    "horizontal_align": "left",
    "vertical_align": "top"
  }
}
```

---

## z_index 层级

| 层级 | 值 | 节点类型 |
|------|---|---------|
| 背景分区 | 0–1 | `isBackground: true` 的 composite_shape 节点 |
| 普通形状 | 10 | 矩形、圆柱、云形、菱形、文档形状等 |
| 文本标签 | 15–20 | `text_shape` 节点（覆盖层标签） |
| 连接线 | 50 | `connector` 节点 |

务必使用正确的层级。`z_index: 10` 的背景节点会渲染到普通形状上面。

---

## 禁止包含的字段

以下字段发送到 API 时将触发错误 2890002：

| 字段 | 类型 | 原因 |
|------|------|------|
| `name` | string | 不在 API 规范中 |
| `label` | string | 不在 API 规范中（请用 `text.text`） |
| `title` | string | 不在 API 规范中 |
| `isBackground` | boolean | MCP 辅助字段——API 调用前自动去除 |
| `group` | string | MCP 辅助字段——API 调用前自动去除 |
| `layer` | number | MCP 辅助字段——API 调用前自动去除 |
| `parentId` | string | MCP 辅助字段——API 调用前自动去除 |
| `kind` | string | MCP 辅助字段——映射到 `composite_shape.type` |
| `styleKey` | string | MCP 辅助字段——解析为样式字段 |
| `fillColor` | string | MCP 辅助字段——映射到 `style.fill_color` |
| `borderColor` | string | MCP 辅助字段——映射到 `style.border_color` |
| 任意自定义键 | any | 不在 API 规范中 |
