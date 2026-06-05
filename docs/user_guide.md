# Jiazi -- 做最简单的python 数据库操作工具

Jiazi 是一个快速处理数据库操作的 Python 库，参考 JFinal ActiveRecord 实现，支持 SQLite 和 MySQL 数据库。

说明：jiazi 取名自 “甲子”、 “架子”、 “夹子” 取用来长久存放数据之意。Python开发简单、轻便，但是网上少有与之匹配的轻便数据库操作工具。

## 安装

```bash
pip install jiazi
```

### 依赖

- Python 3.8+
- pymysql（仅 MySQL 需要，会自动安装）

## 项目结构

```
py-db/
├── jiazi/
│   └── jiazi/
│       ├── __init__.py
│       ├── db.py          # 数据库操作工具类
│       ├── row.py         # 通用数据行对象
│       └── transaction.py # 事务接口
├── tests/
│   └── test_db.py     # 测试文件
└── docs/
    └── user_guide.md  # 用户手册
```

## 快速开始

### 1. 初始化数据库连接

```python
from jiazi import Db

# SQLite 连接
Db.init("sqlite", database="example.db")

# 或内存数据库
Db.init("sqlite", database=":memory:")

# MySQL 连接
Db.init("mysql", host="localhost", user="root", password="", database="test")
```

### 2. 基本操作

```python
from jiazi import Db, Row

# 创建数据行
user = Row()
user.name = "James"
user.age = 25

# 保存记录
user_id = Db.save("user", user)

# 根据主键查询
user = Db.find_by_id("user", user_id)
print(user.name)  # "James"

# 更新记录
user.name = "UpdatedJames"
Db.update("user", user)

# 删除记录
Db.delete_by_id("user", user_id)
```

## Row 类

Row 是通用的数据行对象，相当于一个通用的 Model。

### 三种读写方式

Row 支持三种等价的读写方式，你可以按喜好混用：

| 方式 | 写 | 读 |
|------|----|----|
| 属性访问 | `row.name = "James"` | `name = row.name` |
| set/get 方法 | `row.set("name", "James")` | `row.get("name")` |
| 字典风格 | `row["name"] = "James"` | `row["name"]` |

### 示例

```python
from jiazi import Row

# 方式1：属性访问（推荐，最简洁）
row = Row()
row.name = "James"
row.age = 25
print(row.name)   # "James"
print(row.age)    # 25

# 方式2：set/get 方法（支持链式调用）
row = Row().set("name", "James").set("age", 25)
name = row.get("name")        # "James"
age = row.get("age")          # 25
city = row.get("city", "Unknown")  # "Unknown"

# 方式3：字典风格
row = Row()
row["name"] = "James"
print(row["name"])  # "James"

# 方法
print(list(row.keys()))    # ["name", "age"]
print(list(row.values()))  # ["James", 25]
print(list(row.items()))   # [("name", "James"), ("age", 25)]
```

### 方法列表

| 方法 | 说明 |
|------|------|
| `set(key, value)` | 设置属性值，支持链式调用 |
| `get(key, default=None)` | 获取属性值 |
| `keys()` | 获取所有属性名 |
| `values()` | 获取所有属性值 |
| `items()` | 获取所有键值对 |

## Db 类

Db 是数据库操作工具类，提供丰富的数据库操作方法。

### 数据库连接

#### `Db.init(db_type, **kwargs)`

初始化数据库连接。

**SQLite:**
```python
Db.init("sqlite", database="example.db")
Db.init("sqlite", database=":memory:")  # 内存数据库
```

**MySQL:**
```python
Db.init(
    "mysql",
    host="localhost",
    port=3306,
    user="root",
    password="your_password",
    database="test",
    charset="utf8mb4"
)
```

### 数据操作

#### `Db.save(table_name, record)`

保存记录到数据库，返回自增 ID。

```python
user = Row()
user.name = "James"
user.age = 25
user_id = Db.save("user", user)
```

#### `Db.update(table_name, record, pk="id")`

更新数据库记录，返回影响行数。

```python
#查询后更新
user = Db.find_by_id("user", 1)
user.name = "NewName"
affected = Db.update("user", user)

#直接更新的方法，不触发查询
user = Row()
user.id = 1
user.name = 'aaa'
Db.update('user',user)


# 指定自定义主键
product = Row()
product.product_id = 100
product.price = 8999
affected = Db.update("product", product, pk="product_id")
```

#### `Db.delete_by_id(table_name, id_value, pk="id")`

根据主键删除记录。

```python
Db.delete_by_id("user", 1)

# 指定自定义主键
Db.delete_by_id("product", 100, pk="product_id")
```

#### `Db.delete(table_name, condition, *args)`

根据条件删除记录。

```python
Db.delete("user", "age < ?", 18)
Db.delete("user", "name LIKE ?", "%test%")
```

#### `Db.find_by_id(table_name, id_value, pk="id")`

根据主键查询记录。

```python
user = Db.find_by_id("user", 1)
if user:
    print(user.name)  # 属性读

# 指定自定义主键
product = Db.find_by_id("product", 100, pk="product_id")
```

#### `Db.find(sql, *args)`

执行 SQL 查询，返回 Row 对象列表。

```python
users = Db.find("SELECT * FROM user WHERE age > ?", 18)
for user in users:
    print(user.name, user.age)
```

#### `Db.find_first(sql, *args)`

执行 SQL 查询，返回第一条记录（无结果返回 None）。

```python
user = Db.find_first("SELECT * FROM user WHERE name = ?", "James")
```

#### `Db.paginate(page_number, page_size, select_sql, from_sql, *args)`

分页查询。

```python
page = Db.paginate(1, 10, "*", "FROM user WHERE age > ?", 18)
print(f"当前页: {page.page_number}")
print(f"每页大小: {page.page_size}")
print(f"总行数: {page.total_rows}")
print(f"总页数: {page.total_pages}")
for user in page.list:
    print(user.name)
```

#### `Db.update_sql(sql, *args)`

执行更新 SQL，返回影响行数。

```python
affected = Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
```

### 参数占位符说明

Jiazi 自动处理内部生成的 SQL 参数占位符：

| 数据库 | 占位符 | 内部方法 | 用户 SQL |
|--------|--------|----------|----------|
| SQLite | `?` | 自动使用 `?` | 请使用 `?` |
| MySQL  | `%s` | 自动使用 `%s` | 请使用 `%s` |

> 内部方法：`save()`、`update()`、`delete_by_id()`、`find_by_id()`、`paginate()` 已自动适配。
>
> 用户 SQL：`find()`、`find_first()`、`delete()`、`update_sql()` 需要根据数据库使用正确的占位符。

### 事务处理

#### `Db.tx(atom_or_func, transaction_level=None)`

执行事务，返回 `True` 表示提交成功，`False` 表示回滚。

**使用 lambda 函数（最简洁）：**
```python
succeed = Db.tx(lambda: Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1) > 0)
```

**使用 IAtom 接口（适合复杂逻辑）：**
```python
from jiazi import IAtom

class TransferAtom(IAtom):
    def run(self):
        Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
        Db.update_sql("UPDATE account SET cash = cash + ? WHERE id = ?", 100, 2)
        return True  # 返回 True 提交事务，False 回滚

succeed = Db.tx(TransferAtom())
```

**指定事务级别：**
```python
succeed = Db.tx(Db.TRANSACTION_SERIALIZABLE, lambda: True)
```

事务级别常量：

| 常量 | 值 | 说明 |
|------|----|------|
| `TRANSACTION_NONE` | 0 | 无事务 |
| `TRANSACTION_READ_UNCOMMITTED` | 1 | 读未提交 |
| `TRANSACTION_READ_COMMITTED` | 2 | 读已提交 |
| `TRANSACTION_REPEATABLE_READ` | 4 | 可重复读 |
| `TRANSACTION_SERIALIZABLE` | 8 | 序列化 |

### 关闭连接

```python
Db.close()
```

### 多数据源

支持同时连接多个不同的数据库，通过 `config_name` 命名并在操作前用 `use()` 切换。

```python
# 初始化多个数据源
Db.init("sqlite", database="local.db", config_name="local")          # 本地 SQLite
Db.init("mysql", host="...", user="root", password="", database="db1", config_name="remote")  # 远程 MySQL
Db.init("sqlite", database=":memory:", config_name="cache")           # 缓存库

# 切换到远程库写入
Db.use("remote").save("user", Row().set("name", "James"))

# 切换到本地库查询
users = Db.use("local").find("SELECT * FROM user")

# 切换到缓存库
Db.use("cache").save("temp", Row().set("key", "session_1"))

# 切回默认数据源
Db.use("default")

# use() 返回 Db 类，支持链式调用 — 切换后所有后续操作自动路由到该数据源
Db.use("remote")
Db.save("user", Row().set("name", "Alice"))
user = Db.find_by_id("user", 1)
```

## 自定义主键

表的主键不是 `id` 时，在相关方法中指定 `pk` 参数即可。

```python
# 创建表（主键为 product_id）
# CREATE TABLE product (product_id INTEGER PRIMARY KEY, name TEXT, price INTEGER)

# 查询
product = Db.find_by_id("product", 100, pk="product_id")

# 更新
product.price = 8999
Db.update("product", product, pk="product_id")

# 删除
Db.delete_by_id("product", 100, pk="product_id")
```

## 事务最佳实践

### 转账示例

```python
def transfer(from_id, to_id, amount):
    succeed = Db.tx(lambda: execute_transfer(from_id, to_id, amount))
    if succeed:
        print("转账成功")
    else:
        print("转账失败")

def execute_transfer(from_id, to_id, amount):
    count1 = Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", amount, from_id)
    count2 = Db.update_sql("UPDATE account SET cash = cash + ? WHERE id = ?", amount, to_id)
    return count1 == 1 and count2 == 1

transfer(1, 2, 100)
```

### 事务回滚

```python
# 返回 False 触发回滚
succeed = Db.tx(lambda: False)
print(succeed)  # False

# 抛出异常也会触发回滚
try:
    Db.tx(lambda: 1 / 0)
except ZeroDivisionError:
    print("事务已回滚")
```

## 注意事项

1. **事务中的操作**: 在事务中调用 `Db.save()`、`Db.update()`、`Db.delete()` 等方法时，不会自动提交，由事务统一控制提交或回滚。

2. **连接管理**: 使用完毕后建议调用 `Db.close()` 关闭连接，但在实际应用中通常会保持连接复用。

3. **SQL 注入**: 所有方法都使用参数化查询，避免 SQL 注入风险。**切勿使用字符串拼接 SQL**。

4. **数据库支持**: 当前支持 SQLite 和 MySQL，使用时需确保已安装对应驱动（SQLite 内置，MySQL 需要安装 `pymysql`）。

5. **占位符**: 用户自定义 SQL 中，SQLite 使用 `?`，MySQL 使用 `%s`。

## 运行测试

```bash
python tests/test_db.py
```

## 参考

本项目参考 JFinal ActiveRecord 实现，保持了相似的 API 风格和设计理念。
