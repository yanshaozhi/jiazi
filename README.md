# Jiazi -- 最简单的python 数据库操作工具

说明：jiazi 取名自 “甲子”、 “架子”、 “夹子” 取用来长久存放数据之意。Python开发简单、轻便，但是网上少有与之匹配的轻便数据库操作工具。

一个受 JFinal ActiveRecord 启发的快速数据库操作库，支持 SQLite 和 MySQL。

## 特性

- 简洁直观的 API
- 支持 SQLite 和 MySQL，自动适配参数占位符（`?` / `%s`）
- Row 数据行对象，支持属性访问（`row.name = 'a'`）、方法调用（`row.set()`）和字典风格（`row["name"]`）
- 事务支持（lambda / IAtom 接口）
- 自定义主键支持
- 分页查询
- 参数化查询防止 SQL 注入

## 安装

### 方式一：pip 安装（暂未上传 PyPI）

```bash
pip install jiazi   # 暂不可用，后续会上传
```

### 方式二：源码安装（推荐）

```bash
git clone https://github.com/example/jiazi.git
cd jiazi
pip install .
```

或者直接本地安装：

```bash
cd 项目目录
pip install .
```

## 快速开始

```python
from jiazi import Db, Row

# 初始化数据库连接
Db.init("sqlite", database="example.db")
# 或
Db.init("mysql", host="localhost", user="root", password="", database="test")

# === Row 的三种读写方式 ===

# 方式1: 属性访问（推荐）
user = Row()
user.name = "James"
user.age = 25

# 方式2: set/get 方法（支持链式调用）
user = Row().set("name", "James").set("age", 25)

# 方式3: 字典风格
user["name"] = "James"

# === 数据库操作 ===

# 保存
user_id = Db.save("user", user)

# 根据 ID 查询
user = Db.find_by_id("user", user_id)

# 更新（属性读写皆可）
user.name = "UpdatedJames"
Db.update("user", user)

# 删除
Db.delete_by_id("user", user_id)

# SQL 查询
users = Db.find("SELECT * FROM user WHERE age > ?", 18)

# 分页
page = Db.paginate(1, 10, "*", "FROM user WHERE age > ?", 18)

# 事务
succeed = Db.tx(lambda: Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1) > 0)
```

> **注意**: 用户自定义 SQL（如 `find()`、`delete()`、`update_sql()`）中的参数占位符，SQLite 使用 `?`，MySQL 使用 `%s`。

## 文档

详见 `docs/user_guide.md`。

## 许可证

MIT License
