# Data-Skill

日常数据分析、数仓开发、SQL 审查、飞书自动化与工作流交付相关的 Skill 合集。这个仓库更像一个工作台：每个子目录对应一个可独立使用或迁移的 skill，通常以 `SKILL.md` 作为入口，部分 skill 还包含脚本、示例数据、模板和参考规范。

## 适合场景

- 快速解读 AB 实验结果，输出业务可读的判断和下一步建议。
- 对 CSV 文件做自动数据概览、质量检查、统计摘要和可视化。
- 生成数仓测试报告、测试 SQL、测试 checklist 和问题记录模板。
- 将中文报表需求或 MRD 转成数仓分层设计、DDL、插入 SQL 和模拟报表布局。
- 修复常见 JSON 格式问题，支持命令行校验、自动修复、格式化和压缩。
- 处理飞书 / Lark 文档、电子表格、多维表格、画板、会议纪要等自动化任务。
- 从对话中抽取待办事项并按时间、负责人、提醒规则创建飞书任务。
- 按项目规范生成 MySQL DDL。
- 优化 Spark SQL，重点处理列裁剪、分区剪枝、广播 Join、数据倾斜和 AQE。
- 对大数据 ETL SQL 做代码审查，发现正确性、质量、性能和规范风险。

## Skill 索引

| Skill | 路径 | 用途 |
| --- | --- | --- |
| AB 测试结果解读 | `ab-test-insight/` | 接收实验数据、背景和产品信息，做显著性检验、业务解读和行动建议。 |
| CSV 数据分析器 | `csv-data-summarizer/` | 使用 Python / pandas 分析 CSV，输出统计摘要、数据质量检查和图表。 |
| 数仓测试 | `data-warehouse-testing/data-warehouse-testing/` | 生成测试报告、测试 SQL、质量检查清单和数仓测试最佳实践参考。 |
| 需求转 SQL | `demand-auto/demand-skill/` | 将报表需求、指标定义、源表信息转为 Spark SQL / Hive SQL / Flink SQL / MaxCompute SQL 交付物。 |
| JSON 修复 | `json-fixer/json-fixer/` | 校验并修复常见 JSON 错误，包含可直接运行的 Python CLI。 |
| 飞书 CLI | `lark-cli/` | 处理飞书文档、Markdown 导入导出、画板、会议、多维表格和电子表格操作。 |
| 飞书待办抽取 | `lark-todo-extractor/` | 从自然语言中识别任务、时间和负责人，生成飞书任务创建流程。 |
| MySQL DDL 生成器 | `mysql-ddl/` | 按命名、索引、默认值和标准字段规范生成 `CREATE TABLE` 语句。 |
| Spark SQL 优化 | `sparkskill/spark-sql-skew optimization/` | 优化 Spark SQL 性能，覆盖数据倾斜、Join、分区和 AQE。 |
| 大数据 ETL CR | `sql-code-review/sql-code-review/` | 审查 ETL SQL 的逻辑正确性、数据质量、性能和代码规范。 |

## 目录结构

```text
Data-Skill/
├── ab-test-insight/
├── csv-data-summarizer/
│   ├── analyze.py
│   ├── examples/
│   └── resources/
├── data-warehouse-testing/
├── demand-auto/
├── json-fixer/
│   └── json-fixer/
│       ├── json_fixer.py
│       └── test_fixer.py
├── lark-cli/
│   ├── bitable/
│   ├── board/
│   ├── import/
│   ├── meetings/
│   ├── read/
│   ├── sheet/
│   └── write/
├── lark-todo-extractor/
├── mysql-ddl/
├── sparkskill/
└── sql-code-review/
```

## 使用方式

### 作为 Skill 集合使用

1. 进入需要的 skill 目录。
2. 先阅读该目录下的 `SKILL.md`，确认触发词、输入要求、输出格式和边界条件。
3. 按你的 Agent / Claude / Codex 环境要求，将对应目录作为一个 skill 导入。
4. 如果 skill 包含 `references/`、`assets/`、`examples/` 或脚本，保持目录结构不变，避免引用失效。

### 直接运行工具脚本

部分 skill 包含可直接执行的脚本。例如 JSON 修复工具：

```bash
cd json-fixer/json-fixer
python json_fixer.py input.json -f -p
```

CSV 数据分析器：

```bash
cd csv-data-summarizer
pip install -r requirements.txt
python analyze.py examples/showcase_financial_pl_data.csv
```

### 飞书相关 skill

`lark-cli/` 和 `lark-todo-extractor/` 面向飞书 / Lark 工作流。使用前需要在本地完成飞书 CLI 或相关 MCP 工具的认证配置。公开仓库中的示例 token、文档 ID、表格 ID 应使用占位符或测试资源，不要提交真实工作空间凭据。

## 维护约定

- 每个 skill 尽量保持独立目录，入口文件命名为 `SKILL.md`。
- 复杂 skill 可以补充 `references/`、`assets/`、`examples/`，但入口文档中应说明何时读取。
- 公开发布前检查是否包含真实 token、内部文档链接、生产表名、客户信息或其他敏感数据。
- 脚本类 skill 建议保留最小可运行示例和依赖说明。
- 如果修改输出格式，优先更新 `SKILL.md` 中的输出契约和示例。

## 当前状态

这是一个个人日常工作 skill 集合，内容会随实际工作流迭代。

## License

This repository is licensed under the MIT License. See `LICENSE` for details.
