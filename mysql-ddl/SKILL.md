---
name: mysql-ddl
description: 生成符合项目数据库规范的 MySQL DDL 语句。用于创建新数据库表、设计表结构或生成 CREATE TABLE 语句。强制执行命名规范、索引规则、默认值和标准字段模式。
disable-model-invocation: true
---

# MySQL DDL 生成器

生成符合项目数据库规范的 MySQL DDL 语句。

## 快速开始

当用户请求创建新表时，按以下流程操作:

1. **理解需求**: 明确表用途、关键字段和关系
2. **加载规范**: 阅读 [reference.md](reference.md) 了解规则
3. **生成 DDL**: 应用所有强制规则
4. **验证**: 输出前使用下方检查清单

## 强制规则摘要

**标准字段** (每个表必须包含):
```sql
`id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT
`create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
`modify_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
`is_del` INT NOT NULL DEFAULT 0
```

**索引要求**:
- 必须添加 `idx_create_time` 和 `idx_modify_time`
- 避免使用唯一索引（使用普通 `KEY` 代替）
- 为所有外键、状态字段和日期字段创建索引

**默认值**:
- 除 `id` 外所有字段必须有默认值
- 数值: `DEFAULT 0`
- 字符串: `DEFAULT ''`
- DateTime: `DEFAULT CURRENT_TIMESTAMP` 或 `DEFAULT '1970-01-01 00:00:00'`
- 仅在语义需要时使用可空: `DEFAULT NULL`

**表配置**:
```sql
ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='表描述'
```

## 验证清单

输出 DDL 前验证:
- [ ] 所有字段都有默认值（除 id 外）
- [ ] 包含标准字段（id, create_time, modify_time, is_del）
- [ ] create_time 和 modify_time 有索引
- [ ] 无 UNIQUE KEY 约束（特殊情况除外）
- [ ] 外键有索引
- [ ] 状态/类型字段有索引
- [ ] 表和所有字段都有 COMMENT
- [ ] 命名规范: 小写加下划线，模块前缀

## 详细规范

详见 [reference.md](reference.md):
- 完整字段类型标准
- 命名规范
- 索引策略详情
- 特殊情况处理

## 输出格式

```sql
-- N. 表描述
CREATE TABLE `table_name` (
  -- 字段（对齐的 COMMENT）
  PRIMARY KEY (`id`),
  -- 索引
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='描述';
```

## 生成后提示

生成 DDL 后，提醒用户:
> "DDL 已生成。后续步骤: (1) 审查 DDL，(2) 手动在 MySQL 中执行，(3) 手动同步到代码中的 GORM model。"
