# Example Output: Agent Token Monitor

## Example Demand

- background: build a monitoring asset for agent token consumption and prevent excessive model cost
- engine: Spark SQL
- source tables:
  - `ods_ai_workflow_workflow_runs_df`
  - `ods_dwd_risk_ai_apps_df`
- metrics:
  - `agent_invoke_cnt_1d`
  - `invoke_tokens_cnt_1d`
- dimensions:
  - `app_name`
  - `date_id`

## Example Answer

### 需求理解与关键假设

- SQL 引擎：Spark SQL
- 建模范围：`ODS -> DIM -> DWD -> ADS`
- 事实表与维度表识别：
  - `ods_ai_workflow_workflow_runs_df` 为事实表，承载工作流执行行为
  - `ods_dwd_risk_ai_apps_df` 为维度表，承载应用属性
- 关键关联假设：`workflow_runs.app_id = apps.id`
- 分区假设：
  - `ods_ai_workflow_workflow_runs_df` 为全量快照表，若未指定 `T+1`，则按 `pt='${bizdate}'` 取业务分区
  - `ods_dwd_risk_ai_apps_df` 为全量快照表，按 `pt='${bizdate}'` 取应用快照
- 特殊假设：源系统时间存在 `+8h` 偏移，因此在 `DWD` 层统一修正

### 报表样式

- 报表名称：各 Agent Token 消耗监控报表
- 统计粒度：`app_name + date_id`
- 默认筛选：日期区间、应用名称、租户、应用状态
- 展示形式：概览卡片 + 趋势图 + 排行榜 + 明细表

核心展示建议：

| 展示名 | 字段名 | 类型 | 说明 |
| --- | --- | --- | --- |
| 今日调用 tokens | invoke_tokens_cnt_1d | bigint | 当日 token 消耗 |
| 今日调用次数 | agent_invoke_cnt_1d | bigint | 当日 workflow 调用次数 |
| 今日活跃应用数 | active_app_cnt_1d | bigint | 当日有调用的应用数 |
| 今日平均耗时 | avg_elapsed_dur_1d | double | 当日调用平均耗时 |
| 今日异常数量 | exceptions_cnt_1d | bigint | 当日异常总量 |
| 应用名称 | app_name | string | Agent 应用名称 |
| 日期 | date_id | string | 统计日期 |

可视化布局建议：

- 顶部 5 个卡片：今日调用 tokens、今日活跃应用数、今日平均耗时、今日平均步数、今日异常数量
- 中部折线图：按 `date_id` 展示 tokens、调用次数、平均耗时趋势
- 下部左侧排行：按 `invoke_tokens_cnt_1d` 展示应用排行
- 下部右侧明细：按 `app_name + date_id` 展示每日指标

### 分层与表设计

- `DIM`：沉淀应用维表，提供 `app_name`、`mode_code` 等维度
- `DWD`：以工作流执行 ODS 事实表为主表，`LEFT JOIN DIM` 应用维表后沉淀执行明细
- `ADS`：沉淀最终报表指标
- `DWS`：本案例暂不强制建设；当前指标仅为单日同粒度指标，直接在 `ADS` 汇总即可

### 建表语句

#### DIM

```sql
CREATE TABLE IF NOT EXISTS yshopping.dim__ai_workflow_app_df (
    app_id STRING COMMENT '应用id',
    tenant_id STRING COMMENT '租户id',
    app_name STRING COMMENT '应用名称',
    mode_code STRING COMMENT '模式编码',
    icon STRING COMMENT '图标',
    is_able BIGINT COMMENT '是否可用',
    create_time STRING COMMENT '创建时间',
    update_time STRING COMMENT '更新时间',
    workflow_id STRING COMMENT '工作流id',
    description STRING COMMENT '描述',
    creator_id STRING COMMENT '创建者'
)
COMMENT 'dim-大模型-应用维表'
PARTITIONED BY (pt STRING COMMENT '业务日期')
STORED AS PARQUET
TBLPROPERTIES (
    'table.source' = '自定义',
    'table.creator' = 'codex',
    'PARTITION_LIFECYCLE' = '180d',
    'SYNC_METASTORE' = 'on'
);
```

#### DWD

```sql
CREATE TABLE IF NOT EXISTS yshopping.dwd_ai_workflow_workflow_runs_detail_df (
    workflow_runs_id STRING COMMENT '工作流运行id',
    tenant_id STRING COMMENT '租户id',
    app_id STRING COMMENT 'agent应用id',
    app_name STRING COMMENT '应用名称',
    mode_code STRING COMMENT '应用模式编码',
    is_able BIGINT COMMENT '应用是否可用',
    sequence_id STRING COMMENT '序列号',
    workflow_id STRING COMMENT '工作流id',
    workflow_runs_type_code STRING COMMENT '工作流运行类型编码',
    workflow_runs_triggered_from_code STRING COMMENT '触发来源编码',
    version STRING COMMENT '版本',
    graph STRING COMMENT '图配置',
    inputs STRING COMMENT '输入参数',
    workflow_runs_status_code STRING COMMENT '工作流运行状态编码',
    outputs STRING COMMENT '输出结果',
    error STRING COMMENT '报错信息',
    elapsed_dur DOUBLE COMMENT '耗时秒',
    total_tokens BIGINT COMMENT '总计tokens',
    total_steps BIGINT COMMENT '总计步数',
    create_user_role STRING COMMENT '创建者角色',
    creator_id STRING COMMENT '创建者',
    create_time STRING COMMENT '创建时间',
    finish_time STRING COMMENT '完成时间',
    exceptions_cnt BIGINT COMMENT '异常数',
    biz_id STRING COMMENT '业务id'
)
COMMENT 'dwd-大模型-工作流执行明细表'
PARTITIONED BY (pt STRING COMMENT '业务日期')
STORED AS PARQUET
TBLPROPERTIES (
    'table.source' = '自定义',
    'table.creator' = 'codex',
    'PARTITION_LIFECYCLE' = '30d',
    'SYNC_METASTORE' = 'on'
);
```

#### ADS

```sql
CREATE TABLE IF NOT EXISTS yshopping.ads_ai_workflow_invoke_app_target (
    app_name STRING COMMENT '应用名称',
    date_id STRING COMMENT '日期yyyy-mm-dd',
    agent_invoke_cnt_1d BIGINT COMMENT '大模型调用数-最近1天',
    invoke_tokens_cnt_1d BIGINT COMMENT '大模型调用tokens数-最近1天',
    active_app_cnt_1d BIGINT COMMENT '活跃应用数-最近1天',
    avg_elapsed_dur_1d DOUBLE COMMENT '平均耗时-最近1天',
    avg_total_steps_cnt_1d DOUBLE COMMENT '平均步数-最近1天',
    exceptions_cnt_1d BIGINT COMMENT '异常数-最近1天'
)
COMMENT 'ads-大模型-工作流域-应用调用监控指标'
PARTITIONED BY (pt STRING COMMENT '业务日期')
STORED AS PARQUET
TBLPROPERTIES (
    'table.source' = '自定义',
    'table.creator' = 'codex',
    'PARTITION_LIFECYCLE' = '180d',
    'SYNC_METASTORE' = 'on'
);
```

### 装载SQL

#### DIM

```sql
INSERT OVERWRITE TABLE yshopping.dim__ai_workflow_app_df PARTITION (pt='${bizdate}')
SELECT
    t0.id AS app_id,
    t0.tenant_id,
    t0.name AS app_name,
    t0.mode AS mode_code,
    t0.icon,
    t0.is_able,
    t0.create_time,
    t0.update_time,
    t0.workflow_id,
    t0.description,
    t0.create_user AS creator_id
FROM yshopping.ods_dwd_risk_ai_apps_df t0
WHERE t0.pt = '${bizdate}';
```

#### DWD

```sql
INSERT OVERWRITE TABLE yshopping.dwd_ai_workflow_workflow_runs_detail_df PARTITION (pt='${bizdate}')
SELECT
    t0.id AS workflow_runs_id,
    t0.tenant_id,
    t0.app_id,
    t1.app_name,
    t1.mode_code,
    t1.is_able,
    t0.sequence_number AS sequence_id,
    t0.workflow_id,
    t0.type AS workflow_runs_type_code,
    t0.triggered_from AS workflow_runs_triggered_from_code,
    t0.version,
    t0.graph,
    t0.inputs,
    t0.status AS workflow_runs_status_code,
    t0.outputs,
    t0.error,
    t0.elapsed_dur,
    t0.total_tokens,
    t0.total_steps,
    t0.create_user_role,
    t0.create_user AS creator_id,
    from_unixtime(unix_timestamp(t0.create_time) + 28800) AS create_time,
    from_unixtime(unix_timestamp(t0.finish_time) + 28800) AS finish_time,
    t0.exceptions_cnt,
    get_json_object(t0.inputs, '$.id') AS biz_id
FROM yshopping.ods_ai_workflow_workflow_runs_df t0
LEFT JOIN yshopping.dim__ai_workflow_app_df t1
    ON t0.app_id = t1.app_id
   AND t1.pt = '${bizdate}'
WHERE t0.pt = '${bizdate}';
```

#### ADS

```sql
INSERT OVERWRITE TABLE yshopping.ads_ai_workflow_invoke_app_target PARTITION (pt='${bizdate}')
SELECT
    t0.app_name,
    substr(t0.create_time, 1, 10) AS date_id,
    COUNT(t0.workflow_runs_id) AS agent_invoke_cnt_1d,
    SUM(t0.total_tokens) AS invoke_tokens_cnt_1d,
    COUNT(DISTINCT t0.app_id) AS active_app_cnt_1d,
    AVG(t0.elapsed_dur) AS avg_elapsed_dur_1d,
    AVG(t0.total_steps) AS avg_total_steps_cnt_1d,
    SUM(coalesce(t0.exceptions_cnt, 0)) AS exceptions_cnt_1d
FROM yshopping.dwd_ai_workflow_workflow_runs_detail_df t0
WHERE t0.pt = '${bizdate}'
GROUP BY
    t0.app_name,
    substr(t0.create_time, 1, 10);
```

### 任务命名建议

- 开发任务：
  - `sql_dwd_ai_workflow_workflow_runs_detail_df`
  - `sql_dim__ai_workflow_app_df`
  - `sql_ads_ai_workflow_invoke_app_target`
- 转换任务：
  - `trans_dwd_ai_workflow_workflow_runs_detail_df`
  - `trans_dim__ai_workflow_app_df`
  - `trans_ads_ai_workflow_invoke_app_target`
- 备份任务：
  - `bak_ads_ai_workflow_invoke_app_target`

### 风险与待确认项

- `inputs` 的 JSON 路径是否固定为 `$.id` 需要业务确认
- 应用表是否一定是每日快照，需要确认是否存在 `max(pt)` 回溯逻辑
- 若后续增加 `30d`、`3m` 等周期指标，建议补建 `DWS`
- `workflow_runs_type_code`、`workflow_runs_status_code`、`mode_code` 当前未补齐字典 `name` 字段，若需要展示中文含义需补充维表
