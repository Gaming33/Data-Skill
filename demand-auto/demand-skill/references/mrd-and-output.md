# MRD And Output Contract

## Table Of Contents

- 1. Intake Template
- 2. Minimal Inputs
- 3. Missing-Info Defaults
- 4. Output Contract
- 5. Report Style Patterns
- 6. Compact Example

## 1. Intake Template

Rebuild the requirement into this structure before writing SQL:

```markdown
### 需求背景
- 当前业务背景：
- 要解决的问题：
- 目标使用场景：

### 交付物
- 需要交付：表 / 报表 / 查询 SQL / 任务
- 是否需要建表：

### SQL 引擎
- Spark SQL / Hive SQL / Flink SQL / MaxCompute SQL

### 指标口径
| 指标名 | 指标中文名 | 业务口径 | 技术口径 | 粒度 | 周期 |
| --- | --- | --- | --- | --- | --- |

### 数据来源
| 来源表 | 层级 | 表角色(事实/维度) | 主键/关联键 | 分区字段 | 存储策略 | 枚举值/删除标记/备注 |
| --- | --- | --- | --- | --- | --- | --- |

### 补充信息
- 业务日期：
- 特殊过滤条件：
- 时区修正：
- MCP 信息：
```

## 2. Minimal Inputs

If the user gives only free text, try to extract at least:

- business goal
- one or more metrics
- one or more source tables
- expected deliverable

Proceed with assumptions if one of these is missing.

## 3. Missing-Info Defaults

- SQL engine: `Spark SQL`
- deliverable: report style + target table DDL + insert SQL
- no domain: infer from the source semantics; if still unclear, use a neutral domain name and call it out
- no table role:
  - user or entity behavior tables default to fact tables
  - profile, config, dictionary, category, or master data tables default to dimension tables
- no join relationship: same-name fields first, then the most semantically aligned keys
- no partition rule:
  - `_di/_hi/_ri`: use business-date partition filtering
  - `_df/_hf`: assume `max(pt)` unless the user explicitly mentions `T+1`
- no enum mapping: keep the original code field and mention that the display name needs a dictionary source

## 4. Output Contract

Use this order:

```markdown
## 需求理解与关键假设
- SQL 引擎：
- 建模范围：
- 事实表与维度表识别：
- 关键关联假设：
- 分区假设：

## 报表样式
- 报表名称：
- 统计粒度：
- 默认筛选：
- 展示形式：

| 展示名 | 字段名 | 类型 | 说明 |
| --- | --- | --- | --- |

## 分层与表设计
- DIM：
- DWD：
- DWS：
- ADS：

## 建表语句
### DIM
```sql
-- DDL
```

### DWD
```sql
-- DDL
```

### DWS
```sql
-- DDL
```

### ADS
```sql
-- DDL
```

## 装载SQL
### DIM
```sql
-- INSERT
```

### DWD
```sql
-- INSERT
```

### DWS
```sql
-- INSERT
```

### ADS
```sql
-- INSERT
```

## 任务命名建议
- 开发任务：
- 转换任务：
- 备份任务：

## 风险与待确认项
- 未提供的字段关系
- 未提供的枚举映射
- 未验证的分区口径
```

If a layer is not needed, say why it is omitted.
If both fact and dimension sources exist, explain the `ODS -> DIM -> DWD` path explicitly.

## 5. Report Style Patterns

Simulate the report layout from the requirement; do not pretend to have queried the real data.

### Monitoring Dashboard

Use this when the demand is about monitoring, health checks, cost, efficiency, token usage, or anomaly tracking.

- top summary cards:
  - total metric today
  - active object count today
  - average duration
  - average steps or exception count
- middle trend chart:
  - date on x-axis
  - key metrics on y-axis
- lower region:
  - ranking board by app or object
  - detail table by date or object

### Detail Table Report

Use this when the demand is mostly reconciliation, review, or export.

- filters: date range, status, category, tenant, app, operator
- table columns: dimensions first, then metrics, then status or timestamps

### Multi-Chart Theme

Use this when the demand clearly compares multiple apps, agents, or categories over time.

- one chart per metric group
- each chart keeps one grain
- avoid mixing count, amount, and rate in one y-axis unless the user asks for it

## 6. Compact Example

Example demand summary:

- background: monitor Agent token consumption and prevent excessive cost
- engine: Spark SQL
- source tables:
  - `ods_ai_workflow_workflow_runs_df`
  - `ods_dwd_risk_ai_apps_df`
- metrics:
  - `agent_invoke_cnt_1d = count(id)`
  - `invoke_tokens_cnt_1d = sum(total_tokens)`
- dimensions:
  - `app_name`
  - `date_id = substr(create_time, 1, 10)`

Recommended output shape:

- `DIM`: `dim__ai_workflow_app_df`
- `DWD`: `dwd_ai_workflow_workflow_runs_detail_df`
- `ADS`: `ads_ai_workflow_invoke_app_target`
- fact/dimension split:
  - `ods_ai_workflow_workflow_runs_df` is the fact source
  - `ods_dwd_risk_ai_apps_df` is the dimension source
  - build `DIM` first, then use the fact ODS table `LEFT JOIN DIM` to build `DWD`
- dashboard layout:
  - summary cards for total tokens, active app count, average duration, exception count
  - daily trend chart by `date_id`
  - app ranking table by token consumption
  - per-app detail trend panels for count, tokens, duration, and exception rate
