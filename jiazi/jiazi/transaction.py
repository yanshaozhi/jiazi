from abc import ABC, abstractmethod


class IAtom(ABC):
    """
    事务接口，用于Db.tx()方法
    
    实现此接口并在run()方法中执行事务操作
    
    示例:
        class MyAtom(IAtom):
            def run(self):
                Db.update("update account set cash = cash - ? where id = ?", 100, 123)
                Db.update("update account set cash = cash + ? where id = ?", 100, 456)
                return True
        
        succeed = Db.tx(MyAtom())
    """
    
    @abstractmethod
    def run(self):
        """
        执行事务操作
        
        Returns:
            bool: 返回True提交事务，返回False回滚事务
        """
        pass