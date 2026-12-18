import requests
from core.global_context import GlobalContext

class RequestClient:
    def __init__(self):
        self.session = requests.Session()
        self.gc = GlobalContext()
        self.timeout = 20

    def get(self, url, params=None, headers=None):
        return self.session.get(url, params=params, headers=headers, timeout=self.timeout)

    def post(self, url, json=None, data=None, params=None, headers=None):
        return self.session.post(url, json=json, data=data, params=params, headers=headers, timeout=self.timeout)

    def put(self, url, json=None, headers=None):
        return self.session.put(url, json=json, headers=headers, timeout=self.timeout)

    def delete(self, url, headers=None):
        return self.session.delete(url, headers=headers, timeout=self.timeout)