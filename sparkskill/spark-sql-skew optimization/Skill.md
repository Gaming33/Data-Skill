---
name: spark-sql-tuning
description: Spark SQL 性能优化。用户提供 SQL 文件或 SQL 片段时，输出优化后的 SQL 并说明优化点。触发关键词：Spark SQL 优化、SQL性能优化、查询慢、Join 优化、数据倾斜、AQE。
---

# Spark SQL 性能优化（Spark 3.x）

本技能的核心目标是：在确保最终输出结果与原始 SQL 完全一致的前提下，优化 SQL 执行性能。

## 工作流程

当用户提供 SQL 脚本（如 `my_task.sql`）并要求做性能优化时，按以下步骤执行：

1. 分析用户提供的 SQL 脚本，确认最终输出结果的位置与核心处理逻辑。

2. 按照下方 8 条优化规则逐项识别可优化点。谨慎使用规则之外的优化手段，避免优化后 SQL 与原始 SQL 的最终结果不一致。

3. 输出优化后的完整 SQL，并写入文件（如 `my_task_optimized.sql`）。

4. 再次检查优化前后在结果逻辑上的一致性；如果存在不一致风险，重新调整优化方案。

5. 逐条列出优化点说明，格式如下：

```
优化点说明

| # | 优化点 | 原写法 | 优化后 | 预期收益 |
|---|--------|--------|--------|---------|
| 1 | ... | ... | ... | ... |
```

---

## 优化规则（按优先级排序）

### 1. 列剪枝：禁止 SELECT *

```sql
-- ❌ 原始
SELECT * FROM user_events;

-- ✅ 优化：仅保留下游实际用到的列
SELECT user_id, event, dt FROM user_events;
```

**收益**：减少 IO 和内存开销，尤其对 Parquet 等列式存储收益明显。  
**前提**：必须明确下游实际使用的全部字段，才能安全删除冗余列。不能为优化而盲目删列，否则会导致结果不一致。

---

### 2. 谓词下推：过滤条件尽早执行

```sql
-- ❌ 原始：先 JOIN 再过滤
SELECT * FROM user_events a
JOIN user_profiles b ON a.user_id = b.user_id
WHERE a.dt = '2026-03-12';

-- ✅ 优化：先过滤再 JOIN，结果集保持不变
SELECT a.*, b.*
FROM (SELECT * FROM user_events WHERE dt = '2026-03-12') a
JOIN user_profiles b
  ON a.user_id = b.user_id;
```

**收益**：尽早缩小参与 JOIN 的数据规模，降低 Shuffle 开销。

---

### 3. 避免重复子查询：优先用 CTE 复用

```sql
-- ❌ 原始：同一子查询被扫描两次
SELECT * FROM (SELECT * FROM user_events WHERE dt = '2026-03-12') a
WHERE event = 'click'
UNION ALL
SELECT * FROM (SELECT * FROM user_events WHERE dt = '2026-03-12') b
WHERE event = 'buy';

-- ✅ 优化：用 CTE 复用，避免重复扫描且输出结果不变
WITH base AS (
  SELECT * FROM user_events WHERE dt = '2026-03-12'
)
SELECT * FROM base WHERE event = 'click'
UNION ALL
SELECT * FROM base WHERE event = 'buy';
```

---

### 4. 分区剪枝：确保过滤条件命中分区字段

```sql
-- ❌ 原始：对分区字段做函数转换，导致分区剪枝失效
SELECT * FROM user_logs WHERE DATE_FORMAT(dt, 'yyyy-MM') = '2026-03';

-- ✅ 优化：直接对分区字段过滤，避免边界时间漏数
SELECT *
FROM user_logs
WHERE dt >= '2026-03-01' AND dt < '2026-04-01';
```

**注意**：对分区字段做 `CAST`、`DATE_FORMAT`、`SUBSTR` 等函数处理，通常会让分区剪枝失效，导致扫描范围扩大。

---

### 5. 广播小表（Broadcast Join）

```sql
-- ✅ 明确知道小表时，加 BROADCAST Hint
SELECT /*+ BROADCAST(dim) */ a.user_id, a.event, b.category
FROM user_events a
JOIN dim_category b ON a.category_id = b.category_id;
```

**判断依据**：维度表、字典表、配置表等小表，通常行数小于 100 万或体积小于 50 MB 时，可考虑加广播 Hint。  
**注意**：Spark 3.2+ 的 AQE 可能自动选择广播 Join，但当统计信息不准确时，手动 Hint 往往更稳定。

---

### 6. 避免笛卡尔积和隐式 JOIN

```sql
-- ❌ 忘写 ON 条件导致笛卡尔积
SELECT a.*, b.* FROM table_a a, table_b b WHERE a.dt = '2026-03-12';

-- ✅ 补全 JOIN 条件，结果字段保持一致
SELECT a.*, b.*
FROM table_a a
JOIN table_b b ON a.user_id = b.user_id
WHERE a.dt = '2026-03-12';
```

---


### 7. Group By 数据倾斜：三步加盐聚合

**判断依据**：某个 `GROUP BY` key 的数据量明显高于其他 key，呈现长尾分布。  
**适用场景**：`SUM`、`COUNT(*)`、`MAX`、`MIN` 等可分拆聚合；`AVG` 也可以，但需要改写为 `SUM / COUNT` 的形式。  
**重要限制**：**不适用于 `COUNT(DISTINCT ...)`**。同一个值被打散到多个盐值桶后，会发生重复计数，导致结果偏大。

```sql
-- ❌ 原始：直接 GROUP BY，热点 user_id 会把某个分区拖得很慢
SELECT user_id, COUNT(*) AS order_cnt, SUM(amount) AS total_amount
FROM orders
WHERE status = 'paid'
GROUP BY user_id;

-- ✅ 优化：先加盐打散，再做两阶段聚合
WITH salted_orders AS (
  -- Step 1：先给每行数据生成 salt，只生成一次
  SELECT
    user_id,
    amount,
    CAST(FLOOR(RAND() * 40) AS INT) AS salt
  FROM orders
  WHERE status = 'paid'
),
stage1 AS (
  -- Step 2：按 user_id + salt 做局部聚合，把热点 key 拆成 40 份
  SELECT
    user_id,
    salt,
    COUNT(*) AS partial_cnt,
    SUM(amount) AS partial_sum
  FROM salted_orders
  GROUP BY user_id, salt
)
-- Step 3：按原始 user_id 再聚合一次，合并 40 份局部结果
SELECT
  user_id,
  SUM(partial_cnt) AS order_cnt,
  SUM(partial_sum) AS total_amount
FROM stage1
GROUP BY user_id;
```

**为什么这样写更安全**：不要在同一层 `SELECT` 和 `GROUP BY` 中分别写两次 `RAND()`。应先在子查询或 CTE 中把 `salt` 固化，再参与聚合。这样更直观，也能避免非确定性表达式带来的结果风险。  
**补充说明**：如果原 SQL 中还包含 `AVG(amount)`，第二阶段不能写成 `AVG(partial_avg)`，而应改为 `SUM(partial_sum) / SUM(partial_cnt)`，否则结果可能不一致。  
**盐值建议**：示例中的 `40` 仅用于演示，实际可从 `8`、`16`、`32` 开始尝试，再结合倾斜程度和任务并行度调整。  

---

### 8. AQE 配置优化

**AQE 能自动处理**：Join 倾斜、Shuffle 小分区合并、动态 Broadcast Join。  
**AQE 处理不了**：`GROUP BY` 倾斜、存储格式问题、低效 SQL 写法以及资源配置问题。

```sql
-- 设置 AQE 合并后分区的目标大小（Spark 3.2+ 通常默认开启）
SET spark.sql.adaptive.advisoryPartitionSizeInBytes = 64m;


-- 调整倾斜判定阈值（默认 5 倍 + 256MB，可适当调低让 AQE 更敏感）
SET spark.sql.adaptive.skewJoin.skewedPartitionFactor = 3;
SET spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes = 67108864; -- 64MB
```

---

再次提醒：本技能的核心目标始终是，在确保最终输出结果与原始 SQL 完全一致的前提下，优化 SQL 执行性能。
