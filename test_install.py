"""Test script to verify the package installation"""

from jiazi import Db, Row

print("Testing PyDB ActiveRecord installation...")

# Test SQLite connection
Db.init("sqlite", database=":memory:")

# Create test table
cursor = Db._get_connection().cursor()
cursor.execute("CREATE TABLE test_user (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
Db._get_connection().commit()
cursor.close()

# Test save
user = Row().set("name", "TestUser")
user_id = Db.save("test_user", user)
print(f"Created user with id: {user_id}")

# Test find_by_id
found = Db.find_by_id("test_user", user_id)
assert found is not None
assert found.get("name") == "TestUser"
print(f"Found user: {found}")

# Test update
found.set("name", "UpdatedUser")
affected = Db.update("test_user", found)
assert affected == 1
print(f"Updated {affected} row(s)")

# Test delete
deleted = Db.delete_by_id("test_user", user_id)
assert deleted == 1
print(f"Deleted {deleted} row(s)")

# Test transaction
from jiazi import IAtom

cursor = Db._get_connection().cursor()
cursor.execute("CREATE TABLE account (id INTEGER PRIMARY KEY AUTOINCREMENT, cash INTEGER)")
cursor.execute("INSERT INTO account (cash) VALUES (1000)")
Db._get_connection().commit()
cursor.close()

class TestAtom(IAtom):
    def run(self):
        Db.update_sql("UPDATE account SET cash = cash - ? WHERE id = ?", 100, 1)
        return True

succeed = Db.tx(TestAtom())
assert succeed
print("Transaction succeeded")

# Clean up
Db.close()

print("\nAll tests passed! Package installation is working correctly.")