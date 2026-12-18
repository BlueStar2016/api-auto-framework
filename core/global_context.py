class GlobalContext:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._data = {}
        return cls._instance

    def set_var(self, key: str, value):
        """新增/覆盖变量"""
        self._data[key] = value

    def get_var(self, key: str, default=None):
        """获取变量"""
        return self._data.get(key, default)

    def del_var(self, key: str):
        """删除变量"""
        if key in self._data:
            del self._data[key]

    def get_all(self):
        """获取全部变量"""
        return self._data.copy()

    def clear(self):
        """清空上下文（不同环境切换时调用）"""
        self._data.clear()