# Jiazi

A fast database operation library inspired by JFinal ActiveRecord, supporting SQLite and MySQL.

## Features

- Simple and intuitive API
- SQLite and MySQL support with automatic placeholder adaption (`?` / `%s`)
- Row data object with three access styles: attribute (`row.name = 'a'`), method (`row.set()`), and dict (`row["name"]`)
- Transaction support (lambda / IAtom interface)
- Custom primary key support
- Pagination support
- Parameterized queries to prevent SQL injection

## Installation

### Option 1: pip install (not yet on PyPI)

```bash
pip install jiazi   # Coming soon you can do it,if you like.
```

### Option 2: Install from source (recommended)

```bash
git clone https://github.com/example/jiazi.git
cd jiazi
pip install .
```

Or directly from your local directory:

```bash
cd /path/to/project
pip install .
```

## Quick Start

```python
from jiazi import Db, Row

# Initialize database connection
Db.init("sqlite", database="example.db")
# or
Db.init("mysql", host="localhost", user="root", password="", database="test")

# === Three ways to use Row ===

# Way 1: Attribute access (recommended)
user = Row()
user.name = "James"
user.age = 25

# Way 2: set/get methods (chainable)
user = Row().set("name", "James").set("age", 25)

# Way 3: Dict-style
user["name"] = "James"

# === Database Operations ===

# Save
user_id = Db.save("user", user)

# Find by ID
user = Db.find_by_id("user", user_id)

# Update
user.name = "UpdatedJames"
Db.update("user", user)

# Delete
Db.delete_by_id("user", user_id)

# SQL query
users = Db.find("SELECT * FROM user WHERE age > ?", 18)

# Pagination
page = Db.paginate(1, 10, "*", "FROM user WHERE age > ?", 18)

# Transaction
succeed = Db.tx(lambda: Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1) > 0)
```

> **Note**: In user-provided SQL (`find()`, `delete()`, `update_sql()`), use `?` for SQLite and `%s` for MySQL.

## Documentation

See `docs/user_guide_en.md` for detailed documentation.

## License

MIT License
