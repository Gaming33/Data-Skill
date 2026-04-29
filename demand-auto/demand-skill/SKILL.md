---
name: demand-skill
description: Generate SQL-only deliverables for simple reporting and warehouse demands from MRD-like inputs such as business background, deliverables, metric definitions, source tables, and optional MCP metadata. Use when Codex needs to convert Chinese report requirements into Spark SQL, Hive SQL, Flink SQL, or MaxCompute SQL DDL plus insert SQL and a simulated report layout, especially for ODS to DWD/DWS/ADS design, naming standards, partition strategy, join inference, and performance-aware SQL generation without querying live data.
---

# Demand Skill

## Goal

Generate SQL tasks, table DDL, and simulated report styles from requirement text only.
Default to `Spark SQL` when the user does not specify an engine.

## Boundaries

Do:
- Rebuild the request into an MRD-style structure.
- Generate `DWD`, `DWS`, `ADS`, or `DIM` designs when the requirement needs them.
- Output SQL, task naming, and simulated report layouts without reading a live database.
- State assumptions explicitly whenever source metadata is incomplete.

Do not:
- Run SQL or inspect data distribution.
- Write Python execution scripts for this skill.
- Pretend that fields, partitions, or enum mappings were validated.

Use MCP only when the user explicitly provides MCP information and asks for stronger metadata or field validation.

## Workflow

1. Normalize the input into five parts: background, deliverables, metric definitions, data sources, and optional MCP/runtime info.
2. Choose the SQL engine.
   - Prefer the user-specified engine.
   - Otherwise use `Spark SQL`.
3. Classify source tables before modeling.
   - Treat fact tables as business behavior or transaction tables such as user actions, order actions, payment actions, workflow runs, logs, and event streams.
   - Treat dimension tables as attribute tables such as user profile, app info, shop info, category info, org info, dictionary info, and status mapping.
   - If a source table mixes behavior and attributes, keep the behavior fields in the fact path and move stable descriptive attributes into the dimension path when reasonable.
4. Decide the modeling scope.
   - If the sources are `ODS`, build dimension-like sources to `DIM` first.
   - Then build `DWD` from the ODS fact table as the driving table, using `LEFT JOIN DIM` to enrich descriptive attributes.
   - Generate downstream `DWS/ADS` only after the `DIM` and `DWD` paths are clear.
   - If the sources are already clean `DWD` or dimension tables, focus on the missing downstream layers.
   - If the user mainly wants a report, still provide the recommended target table design unless the user explicitly forbids table creation.
5. Apply warehouse conventions from [references/warehouse-sql-rules.md](references/warehouse-sql-rules.md).
6. Format the answer using [references/mrd-and-output.md](references/mrd-and-output.md).

## Required Reasoning Rules

- Prefer explicit join relationships from the requirement.
- Distinguish fact and dimension tables first: fact tables describe behavior, dimension tables describe attributes.
- If no join relationship is given, search for same-name fields across tables first.
- If there are no same-name fields, choose the most semantically aligned keys and label that join as an assumption.
- When two detail tables could create many-to-many joins, aggregate or deduplicate before joining.
- For `DIM`, prioritize building from ODS attribute tables before using those attributes anywhere else.
- For `DWD`, keep the fact table as the driving table, enrich it with `LEFT JOIN DIM`, keep detail grain stable, add `code` and `name` fields for enums when possible, and filter logical deletes such as `is_del` or `delete`.
- For `DWS`, group metrics by the same grain and the same period such as `1d`, `30d`, `3m`, `6m`, or `td`.
- For partitioned sources, always use predicate pushdown and partition pruning.
- For `_di`, `_hi`, and `_ri` tables, filter partitions by business date or time.
- For `_df` and `_hf` tables, prefer the user-described `T+1` partition; otherwise state that the SQL assumes the maximum partition.

## Output Contract

Unless the user narrows the scope, always output these sections in order:

1. `需求理解与关键假设`
2. `报表样式`
3. `分层与表设计`
4. `建表语句`
5. `装载SQL`
6. `任务命名建议`
7. `风险与待确认项`

Keep all SQL in fenced code blocks.

## References

- Use [references/mrd-and-output.md](references/mrd-and-output.md) for the intake template, output template, and report-style patterns.
- Use [references/warehouse-sql-rules.md](references/warehouse-sql-rules.md) for naming, partitioning, lifecycle, and optimization rules.
