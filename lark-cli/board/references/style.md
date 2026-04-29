# 画板样式参考

画板图表的调色板、各形状样式键及背景分区规则。

---

## 图表级调色板（palette 参数）

设置 `layout.palette` 为所有自动样式节点应用统一配色主题。

| 调色板 | 主色 | 主填充 | 辅色 | 辅填充 | 强调色 | 强调填充 | 适用场景 |
|--------|------|--------|------|--------|--------|---------|---------|
| `classic` | `#2F88FF` | `#E8F3FF` | `#12B76A` | `#ECFDF3` | `#FB923C` | `#FFF7ED` | 通用（默认） |
| `business` | `#1D4ED8` | `#EFF6FF` | `#0F766E` | `#F0FDFA` | `#B45309` | `#FFFBEB` | 企业/商务 |
| `tech` | `#7C3AED` | `#F5F3FF` | `#0891B2` | `#ECFEFF` | `#059669` | `#ECFDF5` | 技术/工程 |
| `fresh` | `#16A34A` | `#F0FDF4` | `#0284C7` | `#F0F9FF` | `#D97706` | `#FFFBEB` | 产品/创业 |
| `minimal` | `#374151` | `#F9FAFB` | `#6B7280` | `#F3F4F6` | `#9CA3AF` | `#F9FAFB` | 黑白/极简 |

**列含义：**
- `主色` / `主填充` — 循环中的第一个颜色（用于第一组节点）
- `辅色` / `辅填充` — 循环中的第二个颜色
- `强调色` / `强调填充` — 循环中的第三个颜色

调色板颜色按顺序循环应用到各节点：主色 → 辅色 → 强调色 → 主色 → ...

**用法：**

```json
{
  "layout": { "strategy": "layered", "palette": "tech" }
}
```

---

## 各形状样式键（组件上的 styleKey 参数）

在单个组件上使用 `styleKey` 可覆盖该节点的调色板配色。

| styleKey | fill_color | border_color | 默认适用形状 |
|----------|------------|--------------|------------|
| `blue` | `#E8F3FF` | `#2F88FF` | `box`、`decision`（默认） |
| `green` | `#ECFDF3` | `#12B76A` | — |
| `orange` | `#FFF7ED` | `#FB923C` | `db` |
| `purple` | `#F4EBFF` | `#9B5DE5` | `doc` |
| `gray` | `#F2F4F7` | `#98A2B3` | `cloud` |

**边框样式：** 所有预设均为 `solid`。

**覆盖示例：**

```json
{
  "id": "warning_node",
  "label": "警告",
  "styleKey": "orange"
}
```

**自定义颜色**（完全绕过 styleKey）：

```json
{
  "id": "custom",
  "label": "自定义",
  "fillColor": "#FEF3C7",
  "borderColor": "#F59E0B"
}
```

---

## 背景分区样式规则

背景分区是渲染在普通形状后面的 `composite_shape` 节点，用于将节点分组到区域中（泳道、服务层、业务域）。

**约束：**

| 规则 | 值 | 原因 |
|------|---|------|
| `z_index` | 仅 0 或 1 | 必须渲染在普通形状（z_index 10）后面 |
| `fill_opacity` | <= 25 | 超过 25 的值会被 API 拒绝或显示异常 |
| 推荐 `fill_opacity` | 15–20 | 背景不遮挡形状 |
| `border_style` | 推荐 `"dash"` | 在视觉上将分区边界与形状边框区分开 |

**使用 `boardCreateDiagram` 时：**
在组件上设置 `isBackground: true`——`buildDiagramNodes` 会自动强制执行 z_index 和 fill_opacity 约束。不要在节点 API 调用中手动设置这些值。

**直接使用 `boardCreateNodes` 时：**
必须自行确保 z_index 为 0-1，fill_opacity <= 25。

**`boardCreateDiagram` 的背景组件示例：**

```json
{
  "id": "bg_frontend",
  "label": "前端层",
  "isBackground": true,
  "fillColor": "#E8F3FF",
  "x": 60,
  "y": 60,
  "width": 700,
  "height": 400
}
```

**原始 API 节点结构**（用于 `boardCreateNodes`）：

```json
{
  "type": "composite_shape",
  "x": 60, "y": 60, "width": 700, "height": 400,
  "z_index": 1,
  "composite_shape": { "type": "rect" },
  "style": {
    "fill_color": "#E8F3FF",
    "fill_opacity": 20,
    "border_style": "dash",
    "border_color": "#2F88FF"
  },
  "text": {
    "text": "前端层",
    "font_size": 14,
    "font_weight": "bold",
    "horizontal_align": "left",
    "vertical_align": "top"
  }
}
```

---

## 用法示例

### 使用 tech 调色板的图表

```json
{
  "whiteboardId": "abc123",
  "components": [
    { "id": "api",  "label": "API 网关",  "kind": "box" },
    { "id": "svc",  "label": "服务",      "kind": "box" },
    { "id": "db",   "label": "数据库",    "kind": "db"  }
  ],
  "connections": [
    { "from": "api", "to": "svc" },
    { "from": "svc", "to": "db"  }
  ],
  "layout": { "strategy": "layered", "palette": "tech" }
}
```

### island 布局中的背景组件

```json
{
  "id": "bg_services",
  "label": "服务层",
  "isBackground": true,
  "fillColor": "#F5F3FF",
  "group": "__background__",
  "x": 60, "y": 60, "width": 900, "height": 450
}
```

注意：设置 `isBackground: true` 时，该组件会最先渲染（在所有其他节点后面），与其在 `components` 数组中的位置无关。
