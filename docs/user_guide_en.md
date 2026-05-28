# Jiazi User Guide

Jiazi is a fast database operation library inspired by JFinal ActiveRecord, supporting SQLite and MySQL databases.

## Installation

```bash
pip install jiazi
```

### Dependencies

- Python 3.8+
- pymysql (MySQL only, installed automatically)

## Project Structure

```
py-db/
├── jiazi/
│   └── jiazi/
│       ├── __init__.py
│       ├── db.py          # Database operation utility
│       ├── row.py         # Generic data row object
│       └── transaction.py # Transaction interface
├── tests/
│   └── test_db.py     # Test file
└── docs/
    └── user_guide.md  # User guide
```

## Quick Start

### 1. Initialize Database Connection

```python
from jiazi import Db

# SQLite connection
Db.init("sqlite", database="example.db")

# In-memory database
Db.init("sqlite", database=":memory:")

# MySQL connection
Db.init("mysql", host="localhost", user="root", password="", database="test")
```

### 2. Basic Operations

```python
from jiazi import Db, Row

# Create a data row
user = Row()
user.name = "James"
user.age = 25

# Save record
user_id = Db.save("user", user)

# Find by primary key
user = Db.find_by_id("user", user_id)
print(user.name)  # "James"

# Update record
user.name = "UpdatedJames"
Db.update("user", user)

# Delete record
Db.delete_by_id("user", user_id)
```

## Row Class

Row is a generic data row object, equivalent to a universal Model.

### Three Access Styles

Row supports three equivalent read/write styles — mix and match as you like:

| Style | Write | Read |
|-------|-------|------|
| Attribute | `row.name = "James"` | `name = row.name` |
| set/get methods | `row.set("name", "James")` | `row.get("name")` |
| Dict-style | `row["name"] = "James"` | `row["name"]` |

### Examples

```python
from jiazi import Row

# Style 1: Attribute access (recommended, most concise)
row = Row()
row.name = "James"
row.age = 25
print(row.name)   # "James"
print(row.age)    # 25

# Style 2: set/get methods (chainable)
row = Row().set("name", "James").set("age", 25)
name = row.get("name")          # "James"
age = row.get("age")            # 25
city = row.get("city", "Unknown")  # "Unknown"

# Style 3: Dict-style
row = Row()
row["name"] = "James"
print(row["name"])  # "James"

# Utility methods
print(list(row.keys()))    # ["name", "age"]
print(list(row.values()))  # ["James", 25]
print(list(row.items()))   # [("name", "James"), ("age", 25)]
```

### Method Reference

| Method | Description |
|--------|-------------|
| `set(key, value)` | Set a field value (chainable) |
| `get(key, default=None)` | Get a field value |
| `keys()` | Get all field names |
| `values()` | Get all field values |
| `items()` | Get all key-value pairs |

## Db Class

Db is the database operation utility class providing a rich set of methods.

### Database Connection

#### `Db.init(db_type, **kwargs)`

Initialize a database connection.

**SQLite:**
```python
Db.init("sqlite", database="example.db")
Db.init("sqlite", database=":memory:")  # In-memory database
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

### Data Operations

#### `Db.save(table_name, record)`

Save a record to the database and return the auto-increment ID.

```python
user = Row()
user.name = "James"
user.age = 25
user_id = Db.save("user", user)
```

#### `Db.update(table_name, record, pk="id")`

Update a database record and return the number of affected rows.

```python
user = Db.find_by_id("user", 1)
user.name = "NewName"
affected = Db.update("user", user)

# Custom primary key
product = Row()
product.product_id = 100
product.price = 8999
affected = Db.update("product", product, pk="product_id")
```

#### `Db.delete_by_id(table_name, id_value, pk="id")`

Delete a record by primary key.

```python
Db.delete_by_id("user", 1)
Db.delete_by_id("product", 100, pk="product_id")
```

#### `Db.delete(table_name, condition, *args)`

Delete records by condition.

```python
Db.delete("user", "age < ?", 18)
Db.delete("user", "name LIKE ?", "%test%")
```

#### `Db.find_by_id(table_name, id_value, pk="id")`

Find a record by primary key. Returns `None` if not found.

```python
user = Db.find_by_id("user", 1)
if user:
    print(user.name)  # Attribute read

# Custom primary key
product = Db.find_by_id("product", 100, pk="product_id")
```

#### `Db.find(sql, *args)`

Execute a SQL query and return a list of Row objects.

```python
users = Db.find("SELECT * FROM user WHERE age > ?", 18)
for user in users:
    print(user.name, user.age)
```

#### `Db.find_first(sql, *args)`

Execute a SQL query and return the first result. Returns `None` if no results.

```python
user = Db.find_first("SELECT * FROM user WHERE name = ?", "James")
```

#### `Db.paginate(page_number, page_size, select_sql, from_sql, *args)`

Paginated query.

```python
page = Db.paginate(1, 10, "*", "FROM user WHERE age > ?", 18)
print(f"Page: {page.page_number}")
print(f"Page size: {page.page_size}")
print(f"Total rows: {page.total_rows}")
print(f"Total pages: {page.total_pages}")
for user in page.list:
    print(user.name)
```

#### `Db.update_sql(sql, *args)`

Execute an update SQL statement and return the number of affected rows.

```python
affected = Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
```

### Placeholder Reference

Jiazi automatically adapts parameter placeholders for internally generated SQL:

| Database | Placeholder | Internal Methods | User SQL |
|----------|-------------|------------------|----------|
| SQLite   | `?`         | Auto-uses `?`    | Use `?`  |
| MySQL    | `%s`        | Auto-uses `%s`   | Use `%s` |

> **Internal methods** (`save()`, `update()`, `delete_by_id()`, `find_by_id()`, `paginate()`) are fully auto-adapted.
>
> **User SQL** (`find()`, `find_first()`, `delete()`, `update_sql()`) requires you to use the correct placeholder for your database.

### Transactions

#### `Db.tx(atom_or_func, transaction_level=None)`

Execute a transaction. Returns `True` on commit, `False` on rollback.

**Using lambda (most concise):**
```python
succeed = Db.tx(lambda: Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1) > 0)
```

**Using IAtom interface (for complex logic):**
```python
from jiazi import IAtom

class TransferAtom(IAtom):
    def run(self):
        Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
        Db.update_sql("UPDATE account SET cash = cash + ? WHERE id = ?", 100, 2)
        return True  # True = commit, False = rollback

succeed = Db.tx(TransferAtom())
```

**Specifying transaction level:**
```python
succeed = Db.tx(Db.TRANSACTION_SERIALIZABLE, lambda: True)
```

Transaction level constants:

| Constant | Value | Description |
|----------|-------|-------------|
| `TRANSACTION_NONE` | 0 | No transaction |
| `TRANSACTION_READ_UNCOMMITTED` | 1 | Read uncommitted |
| `TRANSACTION_READ_COMMITTED` | 2 | Read committed |
| `TRANSACTION_REPEATABLE_READ` | 4 | Repeatable read |
| `TRANSACTION_SERIALIZABLE` | 8 | Serializable |

### Closing Connection

```python
Db.close()
```

## Custom Primary Key

When your table's primary key is not `id`, specify the `pk` parameter.

```python
# Table: product (primary key = product_id)
# CREATE TABLE product (product_id INTEGER PRIMARY KEY, name TEXT, price INTEGER)

# Query
product = Db.find_by_id("product", 100, pk="product_id")

# Update
product.price = 8999
Db.update("product", product, pk="product_id")

# Delete
Db.delete_by_id("product", 100, pk="product_id")
```

## Transaction Best Practices

### Transfer Example

```python
def transfer(from_id, to_id, amount):
    succeed = Db.tx(lambda: execute_transfer(from_id, to_id, amount))
    if succeed:
        print("Transfer succeeded")
    else:
        print("Transfer failed")

def execute_transfer(from_id, to_id, amount):
    count1 = Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", amount, from_id)
    count2 = Db.update_sql("UPDATE account SET cash = cash + ? WHERE id = ?", amount, to_id)
    return count1 == 1 and count2 == 1

transfer(1, 2, 100)
```

### Transaction Rollback

```python
# Returning False triggers rollback
succeed = Db.tx(lambda: False)
print(succeed)  # False

# Exceptions also trigger rollback
try:
    Db.tx(lambda: 1 / 0)
except ZeroDivisionError:
    print("Transaction rolled back")
```

## Important Notes

1. **Inside transactions**: When calling `Db.save()`, `Db.update()`, `Db.delete()` inside a transaction, changes are NOT auto-committed — the transaction controls commit/rollback.

2. **Connection management**: Call `Db.close()` when done, though in practice connections are typically reused.

3. **SQL injection**: All methods use parameterized queries to prevent SQL injection. **Never use string concatenation for SQL**.

4. **Database support**: Currently supports SQLite and MySQL. Ensure the corresponding driver is installed (SQLite is built-in; MySQL requires `pymysql`).

5. **Placeholders**: In user-provided SQL, use `?` for SQLite and `%s` for MySQL.

## Running Tests

```bash
python tests/test_db.py
```

## References

This project is inspired by JFinal ActiveRecord, maintaining a similar API style and design philosophy.
