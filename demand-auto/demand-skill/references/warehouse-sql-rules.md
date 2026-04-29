# Warehouse SQL Rules

## Table Of Contents

- 1. Supported Engines
- 2. Layering Rules
- 3. Join And Modeling Rules
- 4. Partition Rules
- 5. Naming Standards
- 6. Field Standards
- 7. Task Naming And Lifecycle
- 8. SQL Optimization Rules

## 1. Supported Engines

- Support `Hive SQL`, `Spark SQL`, `Flink SQL`, and `MaxCompute SQL`.
- Default to `Spark SQL` when the user does not specify the engine.
- Prefer widely compatible syntax unless the user explicitly asks for engine-specific functions.

## 2. Layering Rules

### Fact And Dimension Identification

- Treat fact tables as business behavior tables:
  - user login
  - order creation
  - payment success
  - refund action
  - workflow execution
  - event log
- Treat dimension tables as stable attribute tables:
  - user profile
  - app metadata
  - shop attributes
  - category attributes
  - organization attributes
  - dictionary or enum mapping
- If a table contains both behavior and descriptive attributes, prefer this split:
  - business action fields stay in the fact path
  - stable descriptive fields are modeled into `DIM` when they are reusable

### ODS To DIM

- If an `ODS` table is attribute-oriented, build `DIM` first.
- Use `DIM` as the standard source of descriptive attributes such as names, levels, categories, statuses, and owners.
- Keep business keys in `DIM` so downstream fact enrichment can join on them.
- If the source is a full snapshot table, `DIM` should usually also be a full snapshot table unless the user explicitly wants an incremental dimension.

### ODS To DWD

- If the sources are `ODS`, identify the fact-like ODS table as the driving table for `DWD`.
- Build `DIM` first from attribute-like ODS tables, then build `DWD`.
- Generate `DWD` from the ODS fact table with `LEFT JOIN DIM` for descriptive enrichment so fact rows are not lost.
- Keep detail grain stable in `DWD`.
- Preserve source fact keys even after enriching from `DIM`.
- If enum mappings are available, emit both `<field>_code` and `<field>_name`.
- If logical delete fields such as `is_del`, `id_del`, or `delete` exist, filter them in the `WHERE` clause.

### DWD To DWS

- Build `DWS` when the demand contains reusable aggregates, multiple time windows, or multiple same-grain metrics.
- Group metrics by the same grain and same period in one `DWS` table.
- Typical period suffixes:
  - `1d`
  - `1m`
  - `3m`
  - `6m`
  - `1y`
  - `td`
  - `nd`

### DWS To ADS

- Build `ADS` for final report-facing tables.
- If the demand is a simple one-off aggregate and `DWS` adds no reuse value, explain why `DWS` is omitted.

## 3. Join And Modeling Rules

- Use explicit relationships from the MRD first.
- If none are given, prefer same-name fields across tables.
- If same-name fields do not exist, choose the most semantically aligned fields and call that choice an assumption.
- If a fact table joins a dimension table, prefer `LEFT JOIN` from fact to dimension.
- Do not use a dimension table as the driving table for `DWD` unless the user explicitly asks for a dimension-centered dataset.
- When two detail tables may cause many-to-many joins, pre-aggregate or deduplicate each side before joining.
- Prefer dimension joins or aggregated joins over raw detail-to-detail joins for report metrics.

### Fact-To-Dimension DWD Pattern

Preferred pattern:

```sql
WITH dim_app AS (
  SELECT
    app_id,
    app_name,
    mode_code
  FROM dim__ai_workflow_app_df
  WHERE pt = '${bizdate}'
)
SELECT
  f.workflow_runs_id,
  f.app_id,
  d.app_name,
  d.mode_code,
  f.total_tokens
FROM ods_ai_workflow_workflow_runs_df f
LEFT JOIN dim_app d
  ON f.app_id = d.app_id
WHERE f.pt = '${bizdate}';
```

### Multi-To-Many Rewrite Pattern

Bad pattern:

```sql
SELECT t0.user_id, COUNT(DISTINCT t1.sub_order_id)
FROM dwd_user_login_log_di t0
LEFT JOIN dwd_trade_order_detail_di t1
  ON t0.user_id = t1.buyer_id
WHERE t0.pt = '${bizdate}'
  AND t1.pt = '${bizdate}'
GROUP BY t0.user_id;
```

Preferred pattern:

```sql
WITH login_user AS (
  SELECT user_id
  FROM dwd_user_login_log_di
  WHERE pt = '${bizdate}'
  GROUP BY user_id
),
order_agg AS (
  SELECT buyer_id, COUNT(sub_order_id) AS sub_order_cnt
  FROM dwd_trade_order_detail_di
  WHERE pt = '${bizdate}'
  GROUP BY buyer_id
)
SELECT t0.user_id, t1.sub_order_cnt
FROM login_user t0
LEFT JOIN order_agg t1
  ON t0.user_id = t1.buyer_id;
```

## 4. Partition Rules

- Always apply predicate pushdown as early as possible.
- Filter partition fields directly; avoid `CAST`, `DATE_FORMAT`, `SUBSTR`, or similar transforms on partition columns.

### Incremental Tables

For `_di`, `_hi`, and `_ri` tables:

- treat them as incremental
- filter by business date or business hour
- keep the partition range minimal but sufficient for the requested period

### Full Tables

For `_df` and `_hf` tables:

- treat them as snapshot or full tables
- if the user mentions `T+1`, use the corresponding snapshot partition
- otherwise assume `max(pt)` and state that assumption

## 5. Naming Standards

### Table Names

- `ODS`: `ods__{业务数据库名}_{业务数据表名}_存储策略`
- `DWD`: `dwd_{一级数据域}_{二级数据域}_{业务过程或detail}_存储策略`
- `DWS`: `dws_{一级数据域}_{二级数据域}_{颗粒度}_{业务过程或target}_{周期}`
- `ADS`: `ads_{一级应用主题}_{二级应用主题}_{颗粒度}_{业务过程}`
- `DIM`: `dim__{维度定义}_存储策略`
- `TMP`: `tmp_{表名}_{临时表编号}`
- `VIEW`: `view_{表名}`
- backup: `{表名}_bak`

### Storage Strategy

- `i`: increment
- `f`: full

### Default Domains

If the user does not specify a domain, use these mappings when they match the semantics:

- trade / order: `dwd_trade_order_detail_di`
- trade / refund: `dwd_trade_refund_order_detail_di`
- cs / ticket: `dwd_cs_ticket_detail_di`
- cs / repay: `dwd_cs_repay_bill_detail_df`
- coupon / send: `dwd_coupon_send_detail_di`

## 6. Field Standards

### Naming

- boolean-like fields: `is_{content}`
- enum-like fields: `{content}_type` or `{content}_code`
- enum display fields: `{content}_name`
- timestamps and dates: `{content}_date`, `{content}_time`
- rates: `{dimension_}{metric}_rate_{period}`
- amounts: `{dimension_}{metric}_amt_{period}`
- counts: `{dimension_}{metric}_cnt_{period}`
- days: `{dimension_}{metric}_days_{period}`
- latest-value metrics: `{dimension_}{metric}_amt_last1` or `{dimension_}{metric}_cnt_last1`
- duration metrics: `{period1_behavior}_{period2_action}_dur`

### Types

- text: `string`
- date: `string`
- integer: `bigint`
- high-precision amount: `decimal`
- general decimal: `double`
- single enum: `bigint`
- multi enum: `string`
- identifiers: `string`

### DWD Field Composition

- Keep fact identifiers and fact timestamps in `DWD`.
- Add dimension attributes needed by downstream reports directly into `DWD` when they are high-frequency join targets.
- Do not replace the fact foreign key with only the dimension name; keep both id and descriptive fields.

## 7. Task Naming And Lifecycle

### Task Names

- transfer task: `mysql2hive_ods_xx_xxx`
- hive export task: `hive2doris_xx`
- development task: same as the target table name
- transform task: `trans_{table_name}`
- backup task: `bak_{table_name}`
- SQL module task: `sql_{table_name}`
- Java or Python submodule: `java_{action}_{table_name}` or `python_{action}_{table_name}`

### Lifecycle Guidance

- `ODS` full: hour full `3d`, day full `7d~90d`
- `DWD` full: hour full `7d~15d`, day full `7d~30d`
- `DWS` full: hour full `7d~30d`, day full `7d~60d`
- `ADS` full: hour full `7d~30d`, day full `7d~90d`
- `DIM` full: hour full `3d`, day full `90d~360d`
- `ODS` increment: hour increment `30d~180d`, day increment `90d~365d or permanent`
- `DWD` increment: hour increment `60d~180d`, day increment `180d~365d`
- `DWS` increment: hour increment `60d~365d`, day increment `180d~730d`
- `ADS` increment: hour increment `90d~365d`, day increment `180d~730d`
- `DIM`: default to full

## 8. SQL Optimization Rules

Apply these rules without changing result semantics.

### 8.1 Column Pruning

- Never use `SELECT *` in generated production SQL.
- Keep only the fields required by downstream logic.

### 8.2 Predicate Pushdown

- Filter early before joins.
- Keep partition filters on the source scan.

### 8.3 Reuse Shared Logic

- Use `CTE` when the same filtered subset is referenced multiple times.

### 8.4 Partition Pruning

- Filter directly on partition fields and prefer range predicates when applicable.

### 8.5 Broadcast Small Tables

- For clearly small dimension or dictionary tables, consider a broadcast hint when the target engine supports it.

### 8.6 Avoid Cartesian Products

- Never output a multi-table query without explicit join conditions.

### 8.7 Skew Handling

- For skewed `GROUP BY` keys, consider salted two-stage aggregation for `SUM`, `COUNT`, `MAX`, and `MIN`.
- For distinct-heavy workloads, consider `repartition` or `distribute by` before aggregation if the engine supports it.
- Do not use salted aggregation directly for `COUNT(DISTINCT ...)` because it can change the result.

### 8.8 Latest-Value Optimization

When the requirement asks for the latest value per entity and the timestamp is sortable as a string, `MAX(CONCAT(...))` can replace `ROW_NUMBER()` for better performance.
Use it only when:

- the timestamp ordering is reliable
- tie handling is acceptable or another tie-breaker exists
- the concatenated type remains safe for comparison

If correctness is uncertain, keep `ROW_NUMBER()`.
