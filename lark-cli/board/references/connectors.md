# 画板连接线参考

飞书画板 API 中有效连接线节点的构建方法。

---

## 安全连接线节点结构

只包含以下字段。任何其他字段都会触发错误 2890002。

```json
{
  "id": "a__to__b",
  "type": "connector",
  "z_index": 50,
  "connector": {
    "shape": "straight",
    "start": {
      "attached_object": { "id": "nodeA", "snap_to": "right" }
    },
    "end": {
      "attached_object": { "id": "nodeB", "snap_to": "left" },
      "arrow_style": "line_arrow"
    }
  }
}
```

**字段说明：**
- `id` — 可选，但便于引用；必须符合格式规则（最多 100 字符）
- `type` — 固定为 `"connector"`
- `z_index` — 连接线固定使用 50
- `connector.shape` — `"straight"` 或 `"curve"`
- `connector.start.attached_object.id` — 源形状节点的 ID（必须已存在）
- `connector.start.attached_object.snap_to` — 连接到哪一侧
- `connector.end.attached_object.id` — 目标形状节点的 ID
- `connector.end.attached_object.snap_to` — 连接到哪一侧
- `connector.end.arrow_style` — 箭头样式（默认：`"line_arrow"`）

---

## snap_to 可选值

| 值 | 说明 | 适用场景 |
|----|------|---------|
| `top` | 连接到上边缘 | TB（从上到下）布局，源节点向下指 |
| `bottom` | 连接到下边缘 | TB 布局，源节点在上方 |
| `left` | 连接到左边缘 | LR 布局，目标节点从左侧接入 |
| `right` | 连接到右边缘 | LR 布局，源节点从右侧出发 |
| `auto` | API 自动选择最佳连接侧 | 树形、岛式、自由策略；相对位置不确定时 |

**各策略推荐值：**

| 策略 | start snap_to | end snap_to |
|------|--------------|------------|
| `grid` + `direction:'LR'` | `right` | `left` |
| `grid` + `direction:'TB'` | `bottom` | `top` |
| `layered` | `auto` | `auto` |
| `tree` | `auto` | `auto` |
| `island` | `auto` | `auto` |
| `free` | `auto` | `auto` |

**推荐默认值：** 不确定时使用 `auto`——API 会自动计算最短连接路径。

---

## arrow_style 可选值

设置在 `connector.end.arrow_style`：

| 值 | 说明 |
|----|------|
| `none` | 无箭头（纯线条） |
| `line_arrow` | 简单开放箭头（默认） |
| `triangle_arrow` | 实心三角箭头 |
| `empty_triangle_arrow` | 空心三角箭头 |
| `circle_arrow` | 实心圆形端点 |
| `empty_circle_arrow` | 空心圆形端点 |
| `diamond_arrow` | 实心菱形端点 |
| `empty_diamond_arrow` | 空心菱形端点 |

**`boardCreateDiagram` 中的默认值：** `line_arrow`

---

## connector.shape 可选值

| 值 | 说明 |
|----|------|
| `straight` | 连接点之间的直线 |
| `curve` | 连接点之间的贝塞尔曲线 |

---

## 关键规则

1. **不要在源/目标形状节点存在之前创建连接线。**
   API 会验证 `connector.start.attached_object.id` 和 `connector.end.attached_object.id` 引用的节点必须已存在。形状节点必须先提交。

2. **`attached_object.id` 中的 ID 必须与形状节点的 `id` 字段完全匹配。**
   区分大小写，不支持部分匹配。

3. **不要在连接线节点上添加 `x` 或 `y`。**
   连接线位置由 `attached_object` 引用决定。在连接线上设置 `x`/`y` 要么没有效果，要么导致错误 2890002。

4. **所有连接线节点使用 `z_index: 50`。**
   连接线必须渲染在形状（z_index 10）和文本标签（z_index 15–20）的上方。

5. **不要添加 `name`、`label`、`title` 或自定义键。**
   这些字段会触发错误 2890002。

---

## 使用 boardCreateDiagram 时

使用 `connections` 数组——**不要**手动在 `components` 中添加连接线节点：

```json
{
  "components": [
    { "id": "a", "label": "节点 A" },
    { "id": "b", "label": "节点 B" }
  ],
  "connections": [
    {
      "from": "a",
      "to": "b",
      "arrowStyle": "line_arrow"
    }
  ]
}
```

工具自动处理：
- 以正确的 `z_index: 50` 创建连接线节点
- 根据策略选择 `snap_to`（tree/island/layered/free 使用 `auto`，grid 使用方向性值）
- 确保形状节点在连接线节点之前提交

**`connections` 数组字段：**

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `from` | string | 是 | 源组件 id |
| `to` | string | 是 | 目标组件 id |
| `label` | string | 否 | 连接线标签文本 |
| `arrowStyle` | enum | 否 | 默认：`line_arrow` |
