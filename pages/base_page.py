from core.request_client import RequestClient
from core.global_context import GlobalContext

class BasePage:
    def __init__(self):
        self.gc = GlobalContext()
        self.req = RequestClient()
        self.env_conf = self.gc.get_var("env_config")
        self.base_url = self.env_conf["apiurl"]