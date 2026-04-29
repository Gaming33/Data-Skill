# MySQL DDL 设计规范

数据库表设计规范文档。

## 字段类型标准

### 数值类型

| 用途 | 类型 | 默认值 | 示例 |
|---------|------|---------|---------|
| ID（主键/外键） | `BIGINT UNSIGNED NOT NULL` | `DEFAULT 0` | `order_id` |
| 状态/类型枚举 | `TINYINT NOT NULL` | `DEFAULT {value}` | `status`, `order_type` |
| 计数器 | `INT NOT NULL` 或 `BIGINT NOT NULL` | `DEFAULT 0` | `retry_count`, `total_pv` |
| 金额（单位：分） | `BIGINT NOT NULL` | `DEFAULT 0` | `budget`, `unit_price` |

### 字符串类型

| 用途 | 类型 | 默认值 | 示例 |
|---------|------|---------|---------|
| 短代码 | `VARCHAR(32) NOT NULL` | `DEFAULT ''` | `activity_name` |
| 名称 | `VARCHAR(64/128) NOT NULL` | `DEFAULT ''` | `brand_name` |
| 描述 | `VARCHAR(256) NOT NULL` | `DEFAULT ''` | `exception_reason` |
| JSON/长文本 | `VARCHAR(2048) NOT NULL` 或 `TEXT` | `DEFAULT ''` | `coupon_config` |

**规则**: VARCHAR 字段必须使用 `NOT NULL DEFAULT ''`。

### 时间类型

| 用途 | 类型 | 默认值 | 示例 |
|---------|------|---------|---------|
| 自动时间戳 | `DATETIME NOT NULL` | `DEFAULT CURRENT_TIMESTAMP` | `create_time` |
| 自动更新 | `DATETIME NOT NULL` | `DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP` | `modify_time` |
| 业务时间 | `DATETIME NOT NULL` | `DEFAULT '1970-01-01 00:00:00'` | `start_time`, `end_time` |
| 仅日期 | `DATE NOT NULL` | `DEFAULT '1970-01-01'` | `consume_date` |
| 可选时间 | `DATETIME` | `DEFAULT NULL` | `recover_time` |

**规则**: 仅当时间确实可能不存在时（如未来事件）才使用 `DEFAULT NULL`。

## 索引规则

### 必需索引

**必须创建以下索引**:
```sql
KEY `idx_create_time` (`create_time`),
KEY `idx_modify_time` (`modify_time`)
```

### 外键索引

为所有外键创建索引:
```sql
`order_id` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'order ID',
...
KEY ``idx_order_id` (`order_id`)
```

### 状态/类型字段索引

为频繁在 WHERE 子句中使用的字段创建索引:
```sql
`status` TINYINT NOT NULL DEFAULT 1 COMMENT 'Status 1-active 0-inactive',
...
KEY `idx_status` (`status`)
```

### 组合索引

为常见查询模式创建组合索引:
```sql
-- 用于查询: WHERE order_id=? AND user_id=? AND consume_date=?
KEY `idx_order_user_date` (`order_id`, `user_id`, `consume_date`)
```

**排序规则**: 选择性最高的字段在前（基数最大）。

如果字段独立查询，也创建单独索引:
```sql
KEY `idx_order_id` (`order_id`),
KEY `idx_user_id`` (`user_id`),
KEY `idx_consume_date` (`consume_date`),
KEY `idx_order_user_date` (`order_id`, `user_id`, `consume_date`)
```

### 唯一索引规则

**避免在数据库层面使用唯一索引**，使用普通索引代替:

❌ 错误:
```sql
UNIQUE KEY `uk_order_no` (`order_no`)
```

✅ 正确:
```sql
KEY `idx_order_no` (`order_no`)
```

**原因**: 在应用层强制唯一性以保持灵活性。

**例外**: 仅当业务逻辑绝对需要且经过批准时才使用 UNIQUE。

## 命名规范

### 表名

格式: `{模块前缀}_{实体名称}`

示例:
- `gps_order` (GPS 模块，广告订单实体)
- `gps_billing_consume` (GPS 模块，计费消费实体)
- `gps_pickset_spu` (GPS 模块，选品-SPU 关系)

规则:
- 全小写
- 单词间用下划线分隔
- 一致使用模块前缀

### 字段名

规则:
- 全小写，用下划线分隔
- 外键使用 `_id` 后缀: `order_id`, `user_id`
- 时间戳使用 `_time` 后缀: `start_time`, `end_time`, `create_time`
- 日期使用 `_date` 后缀: `consume_date`
- 事件时间使用 `_at` 后缀: `created_at`, `updated_at`

示例:
```sql
`order_id` BIGINT UNSIGNED NOT NULL DEFAULT 0
`start_time` DATETIME NOT NULL DEFAULT '1970-01-01 00:00:00'
`consume_date` DATE NOT NULL DEFAULT '1970-01-01'
```

### 索引名

格式:
- 主键: `PRIMARY KEY`
- 普通索引: `idx_{字段名}` 或 `idx_{字段1}_{字段2}`
- 避免唯一: 所有普通索引使用 `idx_` 前缀

示例:
```sql
PRIMARY KEY (`id`),
KEY `idx_order_id` (`order_id`),
KEY `idx_order_user_date` (`order_id``, `user_id`, `consume_date`)
```

## 标准字段模式

### 每个表必须包含

```sql
`id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
-- 业务字段 --
`create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
`modify_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '修改时间',
`is_del` INT NOT NULL DEFAULT 0 COMMENT '软删除标识',
PRIMARY KEY (`id`),
-- 其他索引 --
KEY `idx_create_time` (`create_time`),
KEY `idx_modify_time` (`modify_time`)
```

### 通用状态字段

```sql
`status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态 1-启用 0-禁用',
...
KEY `idx_status` (`status`)
```

### 通用类型字段

```sql
`order_type` TINYINT NOT NULL DEFAULT 1 COMMENT '订单类型 1-商品 2-品牌',
...
KEY `idx_order_type` (`order_type`)
```

## 默认值要求

**关键规则**: 除 `id` 外，所有字段必须有默认值。

### 默认值表

| 类型 | 默认值 |
|------|---------|
| `BIGINT UNSIGNED` | `DEFAULT 0` |
| `INT` | `DEFAULT 0` |
| `TINYINT` | `DEFAULT 0` 或合适的枚举值 |
| `VARCHAR(*)` | `DEFAULT ''` |
| `TEXT` | `DEFAULT ''` (如果支持) 或设为可空 |
| `DATETIME` (自动) | `DEFAULT CURRENT_TIMESTAMP` |
| `DATETIME` (业务) | `DEFAULT '1970-01-01 00:00:00'` |
| `DATE` | `DEFAULT '1970-01-01'` |
| `DATETIME` (可选) | `DEFAULT NULL` |

### 示例

```sql
-- ✅ 正确
`merchant_id` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '商户ID',
`brand_name` VARCHAR(128) NOT NULL DEFAULT '' COMMENT '品牌名称',
`start_time` DATETIME NOT NULL DEFAULT '1970-01-01 00:00:00' COMMENT '开始时间',

-- ❌ 错误 - 缺少默认值
`merchant_id` BIGINT UNSIGNED NOT NULL COMMENT '商户ID',
`brand_name` VARCHAR(128) NOT NULL COMMENT '品牌名称',
```

## 表配置

每个 CREATE TABLE 必须以以下内容结尾:

```sql
) ENGINE=InnoDB DEFAULT CHARSET=utf=utf8mb4 COMMENT='表描述';
```

必需:
- `ENGINE=InnoDB` (支持事务)
- `DEFAULT CHARSET=utf8mb4` (完整 Unicode 支持，包括 emoji)
- `COMMENT='...'` (描述表用途)

## 注释要求

### 表注释

```sql
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='GPS广告订单表';
```

### 字段注释

每个字段必须有注释:

```sql
`id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '主键ID',
`order_id` BIGINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '广告订单ID',
`status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态 0-待执行 1-执行中 2-已完成',
```

对于枚举类字段，在注释中说明所有可能的值。

## 特殊情况处理

### 可空字段

仅在语义需要时使用可空:

```sql
-- 可选的恢复时间（可能永远不会发生）
`recover_time` DATETIME DEFAULT NULL COMMENT '恢复时间',

-- 结束时间（用于进行中的记录）
`end_time` DATETIME DEFAULT NULL COMMENT '结束时间',
```

大多数字段应该是 `NOT NULL` 并带有适当的默认值。

### 大文本字段

对于非常大的文本 (>2048 字符):

```sql
`content` TEXT NOT NULL COMMENT '内容',
-- 或
`data` JSON NOT NULL COMMENT 'JSON数据',
```

注意: 某些 MySQL 版本中 TEXT 字段可能不支持 DEFAULT。请验证或使用可空。

### 布尔字段

使用 TINYINT 并明确说明值的含义:

```sql
`is_del` INT NOT NULL DEFAULT 0 COMMENT '软删除标识',
`status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态 1-启用 0-禁用',
```

不要使用 BOOLEAN 或 BIT 类型。
