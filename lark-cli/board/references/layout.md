# 画板布局参考

`boardCreateDiagram` 中 5 种布局策略的坐标公式与示例。

---

## 布局策略选择

| 策略 | 适用场景 | 组件必填字段 |
|------|----------|-------------|
| `layered` | 水平分层/分带（流水线阶段、OSI 层级、流程） | `layer`（整数，从 0 开始） |
| `grid` | 规则行列排布（默认，向后兼容） | 无；用 `layout.columns` 设置列数 |
| `tree` | 父子层级（组织图、依赖树） | 非根节点设置 `parentId` |
| `island` | 分组并列（微服务、业务域） | `group`（字符串） |
| `free` | 像素级精确定位 | 每个组件设置 `x` 和 `y` |

---

## 策略：layered（分层）

组件携带 `layer` 整数（从 0 开始），同层节点居中排列。

**必填字段：** `layer`（整数 ≥ 0）

**坐标公式：**

```
stepX = defaults.width + layout.spacingX
stepY = defaults.height + layout.spacingY

// layerIndex = 该层在已排序层列表中的排名（0, 1, 2, ...）
layer_y = layout.startY + layerIndex * stepY

// 同层节点以 startX 为中心展开
within_layer_x = layout.startX + (indexInLayer - (layerSize - 1) / 2) * stepX
```

**连接线吸附：** `auto`（节点可在任意方向相对排列）。

**示例（3 层流水线）：**

```json
{
  "components": [
    { "id": "ingest", "label": "采集", "layer": 0 },
    { "id": "processA", "label": "处理 A", "layer": 1 },
    { "id": "processB", "label": "处理 B", "layer": 1 },
    { "id": "store", "label": "存储", "layer": 2 }
  ],
  "layout": { "strategy": "layered" }
}
```

---

## 策略：grid（网格）

规则的列 × 行布局。未设置 `strategy` 时的默认策略。

**必填字段：** 无（用 `layout.columns` 设置列数）

**坐标公式：**

```
stepX = defaults.width + layout.spacingX
stepY = defaults.height + layout.spacingY

col = component.col ?? (columns ? index % columns : index)
row = component.row ?? (columns ? Math.floor(index / columns) : 0)

x = layout.startX + col * stepX
y = layout.startY + row * stepY
```

**连接线吸附：** LR 方向为 `right`→`left`，TB 方向为 `bottom`→`top`。

**示例（2 列网格）：**

```json
{
  "components": [
    { "id": "a", "label": "A" },
    { "id": "b", "label": "B" },
    { "id": "c", "label": "C" },
    { "id": "d", "label": "D" }
  ],
  "layout": { "strategy": "grid", "columns": 2 }
}
```

---

## 策略：tree（树形）

从根节点开始 BFS 遍历，子节点水平排列在父节点下方。

**必填字段：** 非根组件设置 `parentId`（根节点不需要）

**坐标公式：**

```
stepX = defaults.width + layout.spacingX
stepY = defaults.height + layout.spacingY

// 根节点从 startX 开始，深度为 0
y = layout.startY + depth * stepY

// 兄弟节点以父节点 x 为中心展开
x = parentX + (siblingIndex - (siblingCount - 1) / 2) * stepX
```

**连接线吸附：** `auto`

**示例（2 级树形）：**

```json
{
  "components": [
    { "id": "root", "label": "根节点" },
    { "id": "child1", "label": "子节点 1", "parentId": "root" },
    { "id": "child2", "label": "子节点 2", "parentId": "root" }
  ],
  "layout": { "strategy": "tree" }
}
```

---

## 策略：island（岛式）

组件按 `group` 字符串分组，每个分组是独立的岛。岛与岛之间从左到右排列，中间留有间距。

**必填字段：** `group`（字符串）——相同值的组件归属同一个岛

**坐标公式：**

```
stepX = defaults.width + layout.spacingX
stepY = defaults.height + layout.spacingY
islandColumns = layout.islandColumns（默认：3）
islandGapX = layout.islandGapX（默认：120）

// 岛的偏移量从左到右累加
islandOffsetX = layout.startX + sum_of(prev_island_widths + islandGapX)
islandWidth = min(islandColumns, groupSize) * stepX

// 岛内位置
local_col = indexInGroup % islandColumns
local_row = Math.floor(indexInGroup / islandColumns)

x = islandOffsetX + local_col * stepX
y = layout.startY + local_row * stepY
```

**连接线吸附：** `auto`

**示例（2 个岛）：**

```json
{
  "components": [
    { "id": "svcA", "label": "服务 A", "group": "frontend" },
    { "id": "svcB", "label": "服务 B", "group": "frontend" },
    { "id": "db1",  "label": "数据库 1", "group": "backend" },
    { "id": "db2",  "label": "数据库 2", "group": "backend" }
  ],
  "layout": { "strategy": "island" }
}
```

---

## 策略：free（自由）

精确定位——每个组件提供显式的 `x` 和 `y`，不进行自动布局计算。

**必填字段：** 每个组件的 `x` 和 `y`（缺失时回退：在 `startY` 处按线性行排列）

**坐标公式：**

```
x = component.x ?? layout.startX + index * (defaults.width + layout.spacingX)
y = component.y ?? layout.startY
```

**连接线吸附：** `auto`

**示例：**

```json
{
  "components": [
    { "id": "a", "label": "A", "x": 100, "y": 200 },
    { "id": "b", "label": "B", "x": 500, "y": 100 }
  ],
  "layout": { "strategy": "free" }
}
```

---

## 默认值

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `layout.startX` | 80 | 第一个节点的 X 坐标 |
| `layout.startY` | 80 | 第一个节点的 Y 坐标（或第一层顶部） |
| `layout.spacingX` | 80 | 节点边缘间的水平间距 |
| `layout.spacingY` | 80 | 节点边缘间的垂直间距 |
| `layout.islandColumns` | 3 | 每个岛的列数（island 策略） |
| `layout.islandGapX` | 120 | 岛与岛之间的像素间距 |
| `defaults.width` | 220 | 节点宽度（像素） |
| `defaults.height` | 120 | 节点高度（像素） |

---

## 向后兼容

未设置 `strategy` 的旧调用方仍可正常工作：

| 旧用法 | 等效策略 | 行为 |
|--------|---------|------|
| `direction: 'LR'`（无 `strategy`） | `grid` | 单行从左到右 |
| `direction: 'TB'`（无 `strategy`） | `layered` | 单列从上到下（所有节点在第 0 层） |
| `columns: N`（无 `strategy`） | `grid` | N 列网格 |
| 无 `direction`，无 `strategy` | `grid` | 单行从左到右 |

`direction` 字段保留以向后兼容。当显式设置 `strategy` 时，`direction` 仍可用于 grid 策略的连接线吸附提示。
