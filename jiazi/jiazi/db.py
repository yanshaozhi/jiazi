import sqlite3
import pymysql
from .row import Row
from .transaction import IAtom


class Page:
    """
    分页结果对象
    
    Attributes:
        page_number: 当前页码
        page_size: 每页大小
        total_pages: 总页数
        total_rows: 总行数
        list: 当前页数据列表
    """
    
    def __init__(self, page_number, page_size, total_rows, data):
        self.page_number = page_number
        self.page_size = page_size
        self.total_rows = total_rows
        self.total_pages = (total_rows + page_size - 1) // page_size if page_size > 0 else 0
        self.list = data
    
    def __str__(self):
        return f"Page(page={self.page_number}, size={self.page_size}, total={self.total_rows})"


class Db:
    """
    数据库操作工具类，支持sqlite和mysql
    
    使用示例:
        # 初始化数据库连接
        Db.init("sqlite", database="example.db")
        # 或
        Db.init("mysql", host="localhost", user="root", password="", database="test")
        
        # 保存记录
        user = Row().set("name", "James").set("age", 25)
        Db.save("user", user)
        
        # 根据ID删除（默认主键为'id'）
        Db.delete_by_id("user", 25)
        
        # 指定主键删除
        Db.delete_by_id("user", 25, pk="user_id")
        
        # 根据ID查询
        user = Db.find_by_id("user", 25)
        
        # 更新记录
        user.set("name", "NewName")
        Db.update("user", user)
        
        # SQL查询
        users = Db.find("select * from user where age > ?", 18)
        
        # 分页查询
        page = Db.paginate(1, 10, "select *", "from user where age > ?", 18)
        
        # 事务处理
        succeed = Db.tx(lambda: Db.update_sql("update account set cash = cash - ? where id = ?", 100, 1) > 0)
    """
    
    _connections = {}
    _placeholders = {}
    _default_connection = None
    _current_transaction = None
    _placeholder = "?"  # SQLite uses ?, MySQL uses %s
    
    TRANSACTION_NONE = 0
    TRANSACTION_READ_UNCOMMITTED = 1
    TRANSACTION_READ_COMMITTED = 2
    TRANSACTION_REPEATABLE_READ = 4
    TRANSACTION_SERIALIZABLE = 8
    
    @classmethod
    def init(cls, db_type, config_name="default", **kwargs):
        """
        初始化数据库连接
        
        Args:
            db_type: 数据库类型，支持 "sqlite" 或 "mysql"
            config_name: 数据源名称，默认为 "default"
            **kwargs: 连接参数
                sqlite: database (数据库文件路径)
                mysql: host, port, user, password, database, charset
        """
        if db_type.lower() == "sqlite":
            database = kwargs.get("database", ":memory:")
            conn = sqlite3.connect(database)
            conn.execute("PRAGMA foreign_keys = ON")
            conn.row_factory = sqlite3.Row
        elif db_type.lower() == "mysql":
            host = kwargs.get("host", "localhost")
            port = kwargs.get("port", 3306)
            user = kwargs.get("user", "root")
            password = kwargs.get("password", "")
            database = kwargs.get("database", "")
            charset = kwargs.get("charset", "utf8mb4")
            conn = pymysql.connect(
                host=host,
                port=port,
                user=user,
                password=password,
                database=database,
                charset=charset,
                cursorclass=pymysql.cursors.DictCursor
            )
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        cls._connections[config_name] = conn
        cls._default_connection = conn
        placeholder = "?" if db_type.lower() == "sqlite" else "%s"
        cls._placeholder = placeholder
        cls._placeholders[config_name] = placeholder
    
    @classmethod
    def use(cls, config_name):
        """
        使用指定的数据源
        
        Args:
            config_name: 数据源名称
            
        Returns:
            Db: 返回Db类本身，支持链式调用
        """
        if config_name in cls._connections:
            cls._default_connection = cls._connections[config_name]
            cls._placeholder = cls._placeholders.get(config_name, "?")
        return cls
    
    @classmethod
    def _get_connection(cls):
        """
        获取当前连接
        
        Returns:
            Connection: 数据库连接对象
        """
        if cls._current_transaction is not None:
            return cls._current_transaction
        return cls._default_connection
    
    @classmethod
    def save(cls, table_name, record):
        """
        保存记录到数据库
        
        Args:
            table_name: 表名
            record: Row对象
            
        Returns:
            int: 插入的记录ID
        """
        conn = cls._get_connection()
        keys = list(record.keys())
        values = [record.get(k) for k in keys]
        
        placeholders = ", ".join([cls._placeholder] * len(keys))
        columns = ", ".join(keys)
        
        sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
        
        cursor = conn.cursor()
        cursor.execute(sql, values)
        
        if cls._current_transaction is None:
            conn.commit()
        
        last_id = cursor.lastrowid
        cursor.close()
        
        return last_id
    
    @classmethod
    def update(cls, table_name, record, pk="id"):
        """
        更新数据库记录
        
        Args:
            table_name: 表名
            record: Row对象，必须包含主键字段
            pk: 主键字段名，默认为'id'
            
        Returns:
            int: 更新的行数
        """
        conn = cls._get_connection()
        
        if pk not in record:
            raise ValueError(f"Row must contain '{pk}' field for update")
        
        pk_value = record.get(pk)
        keys = [k for k in record.keys() if k != pk]
        values = [record.get(k) for k in keys]
        values.append(pk_value)
        
        set_clause = ", ".join(f"{k} = {cls._placeholder}" for k in keys)
        
        sql = f"UPDATE {table_name} SET {set_clause} WHERE {pk} = {cls._placeholder}"
        
        cursor = conn.cursor()
        cursor.execute(sql, values)
        
        if cls._current_transaction is None:
            conn.commit()
        
        affected = cursor.rowcount
        cursor.close()
        
        return affected
    
    @classmethod
    def delete_by_id(cls, table_name, id_value, pk="id"):
        """
        根据主键删除记录
        
        Args:
            table_name: 表名
            id_value: 主键值
            pk: 主键字段名，默认为'id'
            
        Returns:
            int: 删除的行数
        """
        conn = cls._get_connection()
        
        sql = f"DELETE FROM {table_name} WHERE {pk} = {cls._placeholder}"
        
        cursor = conn.cursor()
        cursor.execute(sql, (id_value,))
        
        if cls._current_transaction is None:
            conn.commit()
        
        affected = cursor.rowcount
        cursor.close()
        
        return affected
    
    @classmethod
    def delete(cls, table_name, condition, *args):
        """
        根据条件删除记录
        
        Args:
            table_name: 表名
            condition: 条件语句（不含WHERE）
            *args: 条件参数
            
        Returns:
            int: 删除的行数
        """
        conn = cls._get_connection()
        
        sql = f"DELETE FROM {table_name} WHERE {condition}"
        
        cursor = conn.cursor()
        cursor.execute(sql, args)
        
        if cls._current_transaction is None:
            conn.commit()
        
        affected = cursor.rowcount
        cursor.close()
        
        return affected
    
    @classmethod
    def find_by_id(cls, table_name, id_value, pk="id"):
        """
        根据主键查询记录
        
        Args:
            table_name: 表名
            id_value: 主键值
            pk: 主键字段名，默认为'id'
            
        Returns:
            Row: 查询到的记录，不存在返回None
        """
        conn = cls._get_connection()
        
        sql = f"SELECT * FROM {table_name} WHERE {pk} = {cls._placeholder}"
        
        cursor = conn.cursor()
        cursor.execute(sql, (id_value,))
        
        result = cursor.fetchone()
        cursor.close()
        
        if result:
            record = Row()
            if hasattr(result, 'keys'):
                for key in result.keys():
                    record.set(key, result[key])
            elif isinstance(result, dict):
                for key, value in result.items():
                    record.set(key, value)
            else:
                for idx, value in enumerate(result):
                    record.set(str(idx), value)
            return record
        return None
    
    @classmethod
    def find(cls, sql, *args):
        """
        执行SQL查询，返回记录列表
        
        Args:
            sql: SQL查询语句
            *args: SQL参数
            
        Returns:
            list: Row对象列表
        """
        conn = cls._get_connection()
        
        cursor = conn.cursor()
        cursor.execute(sql, args)
        
        results = cursor.fetchall()
        cursor.close()
        
        records = []
        for result in results:
            record = Row()
            if hasattr(result, 'keys'):
                for key in result.keys():
                    record.set(key, result[key])
            elif isinstance(result, dict):
                for key, value in result.items():
                    record.set(key, value)
            else:
                for idx, value in enumerate(result):
                    record.set(str(idx), value)
            records.append(record)
        
        return records
    
    @classmethod
    def find_first(cls, sql, *args):
        """
        执行SQL查询，返回第一条记录
        
        Args:
            sql: SQL查询语句
            *args: SQL参数
            
        Returns:
            Row: 第一条记录，不存在返回None
        """
        conn = cls._get_connection()
        
        cursor = conn.cursor()
        cursor.execute(sql, args)
        
        result = cursor.fetchone()
        cursor.close()
        
        if result:
            record = Row()
            if hasattr(result, 'keys'):
                for key in result.keys():
                    record.set(key, result[key])
            elif isinstance(result, dict):
                for key, value in result.items():
                    record.set(key, value)
            else:
                for idx, value in enumerate(result):
                    record.set(str(idx), value)
            return record
        return None
    
    @classmethod
    def paginate(cls, page_number, page_size, select_sql, from_sql, *args):
        """
        分页查询
        
        Args:
            page_number: 当前页码（从1开始）
            page_size: 每页大小
            select_sql: SELECT部分语句（不含SELECT关键字）
            from_sql: FROM部分语句（包含FROM关键字）
            *args: SQL参数
            
        Returns:
            Page: 分页结果对象
        """
        conn = cls._get_connection()
        
        count_sql = f"SELECT COUNT(*) {from_sql}"
        cursor = conn.cursor()
        cursor.execute(count_sql, args)
        total_rows = cursor.fetchone()[0]
        cursor.close()
        
        offset = (page_number - 1) * page_size
        sql = f"SELECT {select_sql} {from_sql} LIMIT {cls._placeholder} OFFSET {cls._placeholder}"
        
        cursor = conn.cursor()
        cursor.execute(sql, (*args, page_size, offset))
        
        results = cursor.fetchall()
        cursor.close()
        
        records = []
        for result in results:
            record = Row()
            if hasattr(result, 'keys'):
                for key in result.keys():
                    record.set(key, result[key])
            elif isinstance(result, dict):
                for key, value in result.items():
                    record.set(key, value)
            else:
                for idx, value in enumerate(result):
                    record.set(str(idx), value)
            records.append(record)
        
        return Page(page_number, page_size, total_rows, records)
    
    @classmethod
    def update_sql(cls, sql, *args):
        """
        执行更新SQL
        
        Args:
            sql: SQL语句
            *args: SQL参数
            
        Returns:
            int: 影响的行数
        """
        conn = cls._get_connection()
        
        cursor = conn.cursor()
        cursor.execute(sql, args)
        
        if cls._current_transaction is None:
            conn.commit()
        
        affected = cursor.rowcount
        cursor.close()
        
        return affected
    
    @classmethod
    def tx(cls, atom_or_func, transaction_level=None):
        """
        执行事务
        
        Args:
            atom_or_func: IAtom实例或lambda函数
            transaction_level: 事务级别，可选
            
        Returns:
            bool: 事务是否成功提交
        """
        conn = cls._default_connection
        
        if conn is None:
            raise RuntimeError("Database connection not initialized")
        
        old_transaction = cls._current_transaction
        cls._current_transaction = conn
        
        try:
            if transaction_level is not None:
                conn.execute(f"SET TRANSACTION ISOLATION LEVEL {cls._get_transaction_level_str(transaction_level)}")
            
            conn.execute("BEGIN")
            
            if isinstance(atom_or_func, IAtom):
                result = atom_or_func.run()
            else:
                result = atom_or_func()
            
            if result:
                conn.commit()
                return True
            else:
                conn.rollback()
                return False
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cls._current_transaction = old_transaction
    
    @classmethod
    def _get_transaction_level_str(cls, level):
        """
        获取事务级别字符串
        
        Args:
            level: 事务级别常量
            
        Returns:
            str: 事务级别字符串
        """
        level_map = {
            cls.TRANSACTION_NONE: "READ UNCOMMITTED",
            cls.TRANSACTION_READ_UNCOMMITTED: "READ UNCOMMITTED",
            cls.TRANSACTION_READ_COMMITTED: "READ COMMITTED",
            cls.TRANSACTION_REPEATABLE_READ: "REPEATABLE READ",
            cls.TRANSACTION_SERIALIZABLE: "SERIALIZABLE"
        }
        return level_map.get(level, "REPEATABLE READ")
    
    @classmethod
    def close(cls):
        """
        关闭所有数据库连接
        """
        for name, conn in cls._connections.items():
            conn.close()
        cls._connections.clear()
        cls._placeholders.clear()
        cls._default_connection = None