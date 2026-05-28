class Row:
    """
    通用数据行对象，相当于一个通用的Model
    
    支持两种读写方式:
        # 方式1: set/get 方法（支持链式调用）
        row = Row().set("name", "James").set("age", 25)
        name = row.get("name")
        
        # 方式2: 属性访问
        row.username = 'a'
        row.id = 1
        print(row.username)  # 'a'
    """
    
    def __init__(self):
        object.__setattr__(self, '_data', {})
    
    def __getattr__(self, key):
        """属性读: row.age 等价于 row.get('age')"""
        if key.startswith('_'):
            raise AttributeError(key)
        try:
            return self._data[key]
        except KeyError:
            raise AttributeError(f"Row has no attribute '{key}'")
    
    def __setattr__(self, key, value):
        """属性写: row.age = 25 等价于 row.set('age', 25)"""
        if key.startswith('_'):
            object.__setattr__(self, key, value)
        else:
            self._data[key] = value
    
    def set(self, key, value):
        """
        设置属性值（支持链式调用）
        
        Args:
            key: 属性名
            value: 属性值
            
        Returns:
            Row: 返回自身，支持链式调用
        """
        self._data[key] = value
        return self
    
    def get(self, key, default=None):
        """
        获取属性值
        
        Args:
            key: 属性名
            default: 默认值
            
        Returns:
            Any: 属性值
        """
        return self._data.get(key, default)
    
    def keys(self):
        """
        获取所有属性名
        
        Returns:
            list: 属性名列表
        """
        return self._data.keys()
    
    def values(self):
        """
        获取所有属性值
        
        Returns:
            list: 属性值列表
        """
        return self._data.values()
    
    def items(self):
        """
        获取所有键值对
        
        Returns:
            list: 键值对列表
        """
        return self._data.items()
    
    def __len__(self):
        return len(self._data)
    
    def __contains__(self, key):
        return key in self._data
    
    def __getitem__(self, key):
        return self._data.get(key)
    
    def __setitem__(self, key, value):
        self._data[key] = value
    
    def __str__(self):
        return f"Row({self._data})"
    
    def __repr__(self):
        return self.__str__()