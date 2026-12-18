import pytest
import yaml
from core.global_context import GlobalContext
from core.request_client import RequestClient
from pages.order_page import OrderPage
from pages.plm_page import PlmPage
from pages.cmdb_page import CmdbPage

@pytest.fixture(scope="session")
def env_config(request):
    # 从命令行传入 --env test / staging
    env = request.config.getoption("--env", default="test")
    with open("./config/env.yaml", "r", encoding="utf-8") as f:
        all_env = yaml.safe_load(f)
    return all_env[env]

@pytest.fixture(scope="session")
def global_context(env_config):
    gc = GlobalContext()
    gc.clear()
    gc.set_var("env_config", env_config)
    return gc

@pytest.fixture(scope="session")
def login_and_preload_enum(global_context):
    """
    session级fixture：整个测试会话只登录一次，再拉取PLM、ORDER、CMDB枚举
    【需求3：全局只登录一次；需求2：提前拉枚举存入全局】
    """
    gc = global_context
    env_conf = gc.get_var("env_config")
    req = RequestClient()
    login_url = env_conf["apiurl"] + env_conf["login_path"]
    login_body = {"username": env_conf["username"], "password": env_conf["password"]}
    resp = req.post(login_url, json=login_body)
    token = resp.json()["data"]["token"]
    gc.set_var("token", token)

    # 前置拉取枚举、型号数据，存入全局
    plm = PlmPage()
    plm.get_plm_model()
    order = OrderPage()
    order.get_order_enum()
    cmdb = CmdbPage()
    cmdb.get_cmdb_enum()
    yield gc