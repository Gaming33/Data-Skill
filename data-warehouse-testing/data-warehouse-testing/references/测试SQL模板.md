# 数仓测试SQL模板库

> 基于175+份测试报告沉淀的标准验证SQL模板
> 所有SQL均符合规范：包含表空间全称 + 分区条件

---

## 1. 基础完整性检查

### 1.1 主键唯一性检查

```sql
-- 检查主键是否有重复
SELECT 
    {primary_key}, 
    COUNT(*) as cnt
FROM {table_name}
WHERE pt = '${bizdate}'
GROUP BY {primary_key}
HAVING COUNT(*) > 1;

-- 带业务含义的详细检查
SELECT 
    '{table_name}' as table_name,
    '{primary_key}' as primary_key,
    COUNT(*) as total_records,
    COUNT(DISTINCT {primary_key}) as unique_records,
    COUNT(*) - COUNT(DISTINCT {primary_key}) as duplicate_count
FROM {table_name}
WHERE pt = '${bizdate}';
```

### 1.2 空值率检查

```sql
-- 单字段空值率
SELECT 
    '{field_name}' as field_name,
    COUNT(*) as total_cnt,
    SUM(CASE WHEN {field_name} IS NULL THEN 1 ELSE 0 END) as null_cnt,
    ROUND(SUM(CASE WHEN {field_name} IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as null_rate_pct
FROM {table_name}
WHERE pt = '${bizdate}';

-- 多字段空值率批量检查
SELECT 
    'field1' as field_name,
    COUNT(*) as total_cnt,
    SUM(CASE WHEN field1 IS NULL THEN 1 ELSE 0 END) as null_cnt,
    ROUND(SUM(CASE WHEN field1 IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as null_rate_pct
FROM {table_name}
WHERE pt = '${bizdate}'
UNION ALL
SELECT 
    'field2' as field_name,
    COUNT(*) as total_cnt,
    SUM(CASE WHEN field2 IS NULL THEN 1 ELSE 0 END) as null_cnt,
    ROUND(SUM(CASE WHEN field2 IS NULL THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 2) as null_rate_pct
FROM {table_name}
WHERE pt = '${bizdate}';
```

### 1.3 枚举值检查

```sql
-- 枚举值分布检查
SELECT 
    {enum_field}, 
    COUNT(*) as cnt,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 2) as pct
FROM {table_name}
WHERE pt = '${bizdate}'
GROUP BY {enum_field}
ORDER BY cnt DESC;

-- 枚举值合法性检查（检查是否有不在预期范围内的值）
SELECT 
    {enum_field},
    COUNT(*) as cnt
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {enum_field} NOT IN ('expected_value1', 'expected_value2', 'expected_value3')
GROUP BY {enum_field};
```

---

## 2. 数值范围检查

### 2.1 基础范围检查

```sql
-- 数值范围统计
SELECT 
    '{field_name}' as field_name,
    MIN({field_name}) as min_val,
    MAX({field_name}) as max_val,
    AVG({field_name}) as avg_val,
    COUNT(*) as total_cnt,
    SUM(CASE WHEN {field_name} IS NULL THEN 1 ELSE 0 END) as null_cnt
FROM {table_name}
WHERE pt = '${bizdate}';

-- 范围外值检查
SELECT 
    COUNT(*) as out_of_range_cnt
FROM {table_name}
WHERE pt = '${bizdate}'
    AND ({field_name} < {min_threshold} OR {field_name} > {max_threshold});
```

### 2.2 业务规则检查

```sql
-- 金额非负检查
SELECT 
    COUNT(*) as negative_amount_cnt,
    MIN(amount) as min_amount
FROM {table_name}
WHERE pt = '${bizdate}'
    AND amount < 0;

-- 比率范围检查（0-1）
SELECT 
    COUNT(*) as invalid_rate_cnt,
    SUM(CASE WHEN rate < 0 OR rate > 1 THEN 1 ELSE 0 END) as out_of_range_cnt
FROM {table_name}
WHERE pt = '${bizdate}';

-- 得分范围检查（0-10）
SELECT 
    COUNT(*) as invalid_score_cnt,
    MIN(score) as min_score,
    MAX(score) as max_score
FROM {table_name}
WHERE pt = '${bizdate}'
    AND (score < 0 OR score > 10);

-- 时间合法性检查
SELECT 
    COUNT(*) as invalid_time_cnt
FROM {table_name}
WHERE pt = '${bizdate}'
    AND ({timestamp_field} > unix_timestamp() * 1000 
         OR {timestamp_field} < 0);
```

---

## 3. 数据量检查

### 3.1 数据量波动检查

```sql
-- 对比今日与昨日数据量
WITH daily_stats AS (
    SELECT 
        '昨日' as day,
        DATE_FORMAT(DATE_ADD(CURRENT_DATE, -1), 'yyyyMMdd') as pt_val,
        COUNT(*) as cnt 
    FROM {table_name} 
    WHERE pt = DATE_FORMAT(DATE_ADD(CURRENT_DATE, -1), 'yyyyMMdd')
    UNION ALL
    SELECT 
        '今日' as day,
        '${bizdate}' as pt_val,
        COUNT(*) as cnt 
    FROM {table_name} 
    WHERE pt = '${bizdate}'
)
SELECT 
    day,
    pt_val,
    cnt,
    LAG(cnt) OVER (ORDER BY pt_val) as prev_cnt,
    ROUND((cnt - LAG(cnt) OVER (ORDER BY pt_val)) * 100.0 / LAG(cnt) OVER (ORDER BY pt_val), 2) as change_pct
FROM daily_stats;
```

### 3.2 连续分区数据量检查

```sql
-- 近7天数据量趋势
SELECT 
    pt,
    COUNT(*) as cnt
FROM {table_name}
WHERE pt >= DATE_FORMAT(DATE_ADD(CURRENT_DATE, -7), 'yyyyMMdd')
GROUP BY pt
ORDER BY pt;
```

---

## 4. 数据一致性检查

### 4.1 上下游一致性检查

```sql
-- 上下游主键对比
SELECT 
    SUM(CASE WHEN a.{join_key} IS NULL THEN 1 ELSE 0 END) as missing_in_upstream,
    SUM(CASE WHEN b.{join_key} IS NULL THEN 1 ELSE 0 END) as missing_in_downstream,
    COUNT(*) as total_joined
FROM (
    SELECT DISTINCT {join_key} 
    FROM {upstream_table} 
    WHERE pt = '${bizdate}'
) a
FULL OUTER JOIN (
    SELECT DISTINCT {join_key} 
    FROM {downstream_table} 
    WHERE pt = '${bizdate}'
) b ON a.{join_key} = b.{join_key};
```

### 4.2 字段值一致性检查

```sql
-- 上下游字段值对比
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN a.{field_name} = b.{field_name} THEN 0 ELSE 1 END) as diff_count,
    ROUND(SUM(CASE WHEN a.{field_name} = b.{field_name} THEN 0 ELSE 1 END) * 100.0 / COUNT(*), 4) as diff_rate
FROM {upstream_table} a
JOIN {downstream_table} b 
    ON a.{join_key} = b.{join_key}
    AND a.pt = '${bizdate}'
    AND b.pt = '${bizdate}';
```

### 4.3 指标计算一致性检查

```sql
-- 汇总指标与明细对比
WITH detail_agg AS (
    SELECT 
        {dim_field},
        SUM({metric_field}) as calculated_total
    FROM {detail_table}
    WHERE pt = '${bizdate}'
    GROUP BY {dim_field}
),
agg_table AS (
    SELECT 
        {dim_field},
        {metric_field} as reported_total
    FROM {agg_table}
    WHERE pt = '${bizdate}'
)
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN ABS(d.calculated_total - a.reported_total) > {threshold} THEN 1 ELSE 0 END) as diff_count
FROM detail_agg d
JOIN agg_table a ON d.{dim_field} = a.{dim_field};
```

---

## 5. 数学关系验证

### 5.1 加减关系验证

```sql
-- 验证 A = B + C
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN ABS({field_a} - ({field_b} + {field_c})) > {threshold} THEN 1 ELSE 0 END) as violation_count
FROM {table_name}
WHERE pt = '${bizdate}';
```

### 5.2 财务指标自洽验证

```sql
-- 交易收入 = 卖家收费 + 买家收费 + 加价 + 差价/分佣/返点 + 其他收入
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN ABS(subord_trade_income_amt - (
        merc_income_amt + buyer_income_amt + add_price_amt + 
        share_brokerage_income_amt + other_income_amt
    )) > 0.01 THEN 1 ELSE 0 END) as violation_count
FROM {table_name}
WHERE pt = '${bizdate}';

-- 毛利 = 交易收入 - B端补贴 - C端补贴 - 正向仓配成本 - 体验成本 - 手续费 - 第三方平台成本
SELECT 
    COUNT(*) as total_records,
    SUM(CASE WHEN ABS(ue_cny - (
        subord_trade_income_amt - platform_subsidy_merc_total_amt - 
        platform_subsidy_buyer_total_amt - ware_delivery_cost_amt - 
        experience_cost_amt - service_charge_total_amt - third_party_cost_amt
    )) > 0.01 THEN 1 ELSE 0 END) as violation_count
FROM {table_name}
WHERE pt = '${bizdate}';
```

---

## 6. 业务逻辑验证

### 6.1 条件逻辑验证

```sql
-- 验证业务规则：如果A条件满足，则B字段必须有值
SELECT 
    COUNT(*) as violation_count
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {condition_a} = true
    AND ({field_b} IS NULL OR {field_b} = '');

-- 验证互斥条件
SELECT 
    COUNT(*) as violation_count
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {condition_a} = true
    AND {condition_b} = true;
```

### 6.2 时间顺序验证

```sql
-- 验证时间顺序：创建 < 支付 < 发货 < 签收
SELECT 
    COUNT(*) as invalid_time_order
FROM {table_name}
WHERE pt = '${bizdate}'
    AND (
        create_time > pay_time 
        OR pay_time > ship_time 
        OR ship_time > receive_time
    );
```

### 6.3 得分计算验证

```sql
-- 得分范围检查（0-10）
SELECT 
    '{score_field}' as score_field,
    MIN({score_field}) as min_score,
    MAX({score_field}) as max_score,
    COUNT(*) as total_records,
    SUM(CASE WHEN {score_field} < 0 OR {score_field} > 10 THEN 1 ELSE 0 END) as out_of_range_count
FROM {table_name}
WHERE pt = '${bizdate}';

-- 得分计算逻辑验证（例如：点击率 = 点击数/曝光数）
SELECT 
    COUNT(*) as calculation_error_count
FROM {table_name}
WHERE pt = '${bizdate}'
    AND ABS(click_rate - (click_cnt * 1.0 / expose_cnt)) > 0.0001;
```

---

## 7. 格式验证

### 7.1 JSON格式验证

```sql
-- JSON字段格式检查
SELECT 
    COUNT(*) as invalid_json_count
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {json_field} IS NOT NULL
    AND get_json_object({json_field}, '$') IS NULL;
```

### 7.2 日期格式验证

```sql
-- 日期格式检查（yyyyMMdd）
SELECT 
    COUNT(*) as invalid_date_format
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {date_field} NOT RLIKE '^[0-9]{8}$';
```

### 7.3 ID格式验证

```sql
-- ID格式检查（纯数字）
SELECT 
    COUNT(*) as invalid_id_format
FROM {table_name}
WHERE pt = '${bizdate}'
    AND {id_field} NOT RLIKE '^[0-9]+$';
```

---

## 8. 性能检查

### 8.1 大表分区检查

```sql
-- 检查分区数据量是否过大（可能导致性能问题）
SELECT 
    pt,
    COUNT(*) as partition_size
FROM {table_name}
WHERE pt >= DATE_FORMAT(DATE_ADD(CURRENT_DATE, -30), 'yyyyMMdd')
GROUP BY pt
HAVING COUNT(*) > 10000000  -- 1000万阈值
ORDER BY partition_size DESC;
```

### 8.2 数据倾斜检查

```sql
-- 检查数据倾斜（某个key的数据量过大）
SELECT 
    {key_field},
    COUNT(*) as cnt
FROM {table_name}
WHERE pt = '${bizdate}'
GROUP BY {key_field}
ORDER BY cnt DESC
LIMIT 10;
```

---

## 9. 使用指南

### 9.1 参数替换说明

| 占位符 | 说明 | 示例 |
|--------|------|------|
| `{table_name}` | 表名 | `du_shucang.ads_xxx` |
| `{field_name}` | 字段名 | `plan_id` |
| `{primary_key}` | 主键字段 | `subord_no` |
| `{bizdate}` | 业务日期 | `20260319` |
| `{min_threshold}` | 最小阈值 | `0` |
| `{max_threshold}` | 最大阈值 | `100` |
| `{threshold}` | 误差阈值 | `0.01` |

### 9.2 SQL规范要求

1. **表空间全称**：必须使用 `du_shucang.table_name` 格式
2. **分区条件**：必须包含 `WHERE pt = '${bizdate}'`
3. **字段别名**：复杂计算必须有清晰的别名
4. **注释**：复杂逻辑必须有注释说明

### 9.3 执行建议

1. **先执行计数类SQL**，确认数据量
2. **逐步细化条件**，避免大结果集
3. **保存执行结果**，作为测试证据
4. **异常情况截图**，便于问题跟踪

---

## 附录：常用表空间前缀

| 业务域 | 表空间前缀 |
|--------|-----------|
| 交易 | `du_shucang.ads_trd_` |
| 商家 | `du_shucang.ads_merc_` |
| 商业化 | `du_shucang.ads_busi_` / `du_shucang.ads_ad_` |
| 国际 | `dw_overseas.ads_ovs_` |
| 用户 | `du_shucang.ads_usr_` |
| 社区 | `du_shucang.ads_soc_` |
| 算法 | `du_shucang.ads_algo_` |
