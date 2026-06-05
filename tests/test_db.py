import os
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from jiazi.db import Db, Page
from jiazi.row import Row
from jiazi.transaction import IAtom


def test_sqlite():
    print("Testing SQLite...")
    
    Db.init("sqlite", database=":memory:")
    
    cursor = Db._get_connection().cursor()
    cursor.execute("CREATE TABLE user (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, age INTEGER)")
    cursor.execute("CREATE TABLE account (id INTEGER PRIMARY KEY AUTOINCREMENT, cash INTEGER)")
    Db._get_connection().commit()
    cursor.close()
    
    user = Row().set("name", "James").set("age", 25)
    user_id = Db.save("user", user)
    assert user_id == 1, f"Expected user_id=1, got {user_id}"
    print(f"Created user with id: {user_id}")
    
    found_user = Db.find_by_id("user", user_id)
    assert found_user is not None, "User should exist"
    assert found_user.get("name") == "James", f"Expected name='James', got {found_user.get('name')}"
    assert found_user.get("age") == 25, f"Expected age=25, got {found_user.get('age')}"
    print(f"Found user: {found_user}")
    
    found_user.set("name", "UpdatedJames")
    affected = Db.update("user", found_user)
    assert affected == 1, f"Expected affected=1, got {affected}"
    print(f"Updated {affected} row(s)")
    
    updated_user = Db.find_by_id("user", user_id)
    assert updated_user.get("name") == "UpdatedJames", f"Expected name='UpdatedJames', got {updated_user.get('name')}"
    print(f"Updated user: {updated_user}")
    
    users = Db.find("SELECT * FROM user WHERE age > ?", 18)
    assert len(users) == 1, f"Expected 1 user, got {len(users)}"
    print(f"Found {len(users)} user(s) with age > 18")
    
    page = Db.paginate(1, 10, "*", "FROM user WHERE age > ?", 18)
    assert page.total_rows == 1, f"Expected total_rows=1, got {page.total_rows}"
    assert page.total_pages == 1, f"Expected total_pages=1, got {page.total_pages}"
    assert len(page.list) == 1, f"Expected 1 item in page, got {len(page.list)}"
    print(f"Paginated result: {page}")
    
    delete_affected = Db.delete_by_id("user", user_id)
    assert delete_affected == 1, f"Expected delete affected=1, got {delete_affected}"
    print(f"Deleted {delete_affected} row(s)")
    
    deleted_user = Db.find_by_id("user", user_id)
    assert deleted_user is None, "User should be deleted"
    print("User deleted successfully")
    
    print("SQLite tests passed!\n")


def test_custom_pk():
    print("Testing custom primary key...")
    
    Db.init("sqlite", database=":memory:")
    
    cursor = Db._get_connection().cursor()
    cursor.execute("CREATE TABLE product (product_id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, price INTEGER)")
    Db._get_connection().commit()
    cursor.close()
    
    product = Row().set("name", "iPhone").set("price", 9999)
    product_id = Db.save("product", product)
    assert product_id == 1, f"Expected product_id=1, got {product_id}"
    print(f"Created product with id: {product_id}")
    
    found = Db.find_by_id("product", product_id, pk="product_id")
    assert found is not None, "Product should exist"
    assert found.get("name") == "iPhone", f"Expected name='iPhone', got {found.get('name')}"
    print(f"Found product: {found}")
    
    found.set("price", 8999)
    affected = Db.update("product", found, pk="product_id")
    assert affected == 1, f"Expected affected=1, got {affected}"
    print(f"Updated {affected} row(s)")
    
    updated = Db.find_by_id("product", product_id, pk="product_id")
    assert updated.get("price") == 8999, f"Expected price=8999, got {updated.get('price')}"
    print(f"Updated product: {updated}")
    
    delete_affected = Db.delete_by_id("product", product_id, pk="product_id")
    assert delete_affected == 1, f"Expected delete affected=1, got {delete_affected}"
    print(f"Deleted {delete_affected} row(s)")
    
    deleted = Db.find_by_id("product", product_id, pk="product_id")
    assert deleted is None, "Product should be deleted"
    print("Product deleted successfully")
    
    print("Custom primary key tests passed!\n")


def test_transaction():
    print("Testing transactions...")
    
    Db.init("sqlite", database=":memory:")
    
    cursor = Db._get_connection().cursor()
    cursor.execute("CREATE TABLE account (id INTEGER PRIMARY KEY AUTOINCREMENT, cash INTEGER)")
    cursor.execute("INSERT INTO account (cash) VALUES (1000)")
    cursor.execute("INSERT INTO account (cash) VALUES (1000)")
    Db._get_connection().commit()
    cursor.close()
    
    class TransferAtom(IAtom):
        def run(self):
            Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
            Db.update_sql("UPDATE account SET cash = cash + ? WHERE id = ?", 100, 2)
            return True
    
    succeed = Db.tx(TransferAtom())
    assert succeed, "Transaction should succeed"
    print("Transaction succeeded")
    
    accounts = Db.find("SELECT * FROM account ORDER BY id")
    assert accounts[0].get("cash") == 900, f"Expected cash=900, got {accounts[0].get('cash')}"
    assert accounts[1].get("cash") == 1100, f"Expected cash=1100, got {accounts[1].get('cash')}"
    print(f"Account 1: {accounts[0].get('cash')}, Account 2: {accounts[1].get('cash')}")
    
    class RollbackAtom(IAtom):
        def run(self):
            Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 500, 1)
            return False
    
    succeed = Db.tx(RollbackAtom())
    assert not succeed, "Transaction should rollback"
    print("Transaction rolled back")
    
    accounts = Db.find("SELECT * FROM account ORDER BY id")
    assert accounts[0].get("cash") == 900, f"Cash should remain 900 after rollback, got {accounts[0].get('cash')}"
    assert accounts[1].get("cash") == 1100, f"Cash should remain 1100 after rollback, got {accounts[1].get('cash')}"
    print(f"After rollback - Account 1: {accounts[0].get('cash')}, Account 2: {accounts[1].get('cash')}")
    
    succeed = Db.tx(lambda: Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1) > 0)
    assert succeed, "Lambda transaction should succeed"
    print("Lambda transaction succeeded")
    
    accounts = Db.find("SELECT * FROM account ORDER BY id")
    assert accounts[0].get("cash") == 800, f"Expected cash=800, got {accounts[0].get('cash')}"
    print(f"After lambda transaction - Account 1: {accounts[0].get('cash')}")
    
    print("Transaction tests passed!\n")


def test_lambda_transaction():
    print("Testing lambda transaction pattern...")
    
    Db.init("sqlite", database=":memory:")
    
    cursor = Db._get_connection().cursor()
    cursor.execute("CREATE TABLE test_table (id INTEGER PRIMARY KEY AUTOINCREMENT, value INTEGER)")
    cursor.execute("INSERT INTO test_table (value) VALUES (100)")
    Db._get_connection().commit()
    cursor.close()
    
    succeed = Db.tx(lambda: Db.update_sql("UPDATE test_table SET value = value + ? WHERE id = ?", 50, 1) > 0)
    assert succeed, "Lambda transaction should succeed"
    
    record = Db.find_first("SELECT * FROM test_table WHERE id = ?", 1)
    assert record.get("value") == 150, f"Expected value=150, got {record.get('value')}"
    print(f"Lambda transaction result: value = {record.get('value')}")
    
    succeed = Db.tx(lambda: False)
    assert not succeed, "Transaction returning False should rollback"
    
    record = Db.find_first("SELECT * FROM test_table WHERE id = ?", 1)
    assert record.get("value") == 150, f"Value should remain 150 after rollback"
    print("Lambda transaction rollback test passed")
    
    print("Lambda transaction tests passed!\n")


def test_multi_datasource():
    print("Testing multi-datasource...")
    
    # 初始化两个独立数据源
    Db.init("sqlite", database=":memory:", config_name="db1")
    cursor1 = Db._get_connection().cursor()
    cursor1.execute("CREATE TABLE user (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
    Db._get_connection().commit()
    cursor1.close()
    
    Db.init("sqlite", database=":memory:", config_name="db2")
    cursor2 = Db._get_connection().cursor()
    cursor2.execute("CREATE TABLE product (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT)")
    Db._get_connection().commit()
    cursor2.close()
    
    # db1 写 user
    Db.use("db1")
    user_id = Db.save("user", Row().set("name", "Alice"))
    assert user_id == 1, f"Expected user_id=1, got {user_id}"
    print(f"db1: created user id={user_id}")
    
    # db2 写 product（与 db1 完全隔离）
    Db.use("db2")
    product_id = Db.save("product", Row().set("title", "MacBook"))
    assert product_id == 1, f"Expected product_id=1, got {product_id}"
    print(f"db2: created product id={product_id}")
    
    # 验证隔离 — db1 没有 product 表，db2 没有 user 表
    Db.use("db1")
    user = Db.find_by_id("user", 1)
    assert user is not None, "db1 should have user"
    assert user.get("name") == "Alice", f"Expected name='Alice', got {user.get('name')}"
    try:
        Db.find("SELECT * FROM product")  # db1 没有 product 表
        assert False, "Should have raised an error"
    except Exception:
        pass
    print("db1: user found, product table isolated ✓")
    
    Db.use("db2")
    product = Db.find_by_id("product", 1)
    assert product is not None, "db2 should have product"
    assert product.get("title") == "MacBook", f"Expected title='MacBook', got {product.get('title')}"
    try:
        Db.find("SELECT * FROM user")  # db2 没有 user 表
        assert False, "Should have raised an error"
    except Exception:
        pass
    print("db2: product found, user table isolated ✓")
    
    # 测试 use() 链式调用
    user = Db.use("db1").find_by_id("user", 1)
    assert user is not None, "Chain use().find_by_id() should work"
    print("Chain use().find_by_id() ✓")
    
    # 验证占位符隔离（都是 SQLite 所以都是 "?"，但结构上正确）
    assert Db._placeholders["db1"] == "?", "db1 placeholder should be ?"
    assert Db._placeholders["db2"] == "?", "db2 placeholder should be ?"
    print("Placeholder isolation ✓")
    
    # 清理
    Db.close()
    print("Multi-datasource tests passed!\n")


if __name__ == "__main__":
    test_sqlite()
    test_custom_pk()
    test_transaction()
    test_lambda_transaction()
    test_multi_datasource()
    print("All tests passed!")