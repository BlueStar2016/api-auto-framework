import jsonpath
from jinja2 import Template
from core.global_context import GlobalContext
from core.http_client import HttpClient
from utils.assert_tool import assert_equal

class StepExecutor:
    def __init__(self, global_ctx: GlobalContext):
        self.gc = global_ctx
        self.http = HttpClient()
        self.resp_cache = {}  # 缓存上一步响应，给提取、断言使用

    def render_template(self, raw_str, data: dict):
        """jinja渲染 {{变量}}"""
        if raw_str is None:
            return raw_str
        tpl = Template(str(raw_str))
        render_data = {**self.gc.get_all(), "data": data}
        return tpl.render(render_data)

    def run_step(self, step: dict, case_data: dict):
        op_type = step.get("操作类型")
        if op_type.startswith("发送请求"):
            return self.do_send_request(step, case_data)
        elif op_type == "提取数据JSON":
            return self.do_extract(step, case_data)
        elif op_type == "断言文本相等":
            return self.do_assert_equal(step, case_data)

    def do_send_request(self, step, case_data):
        method = op_type.split("POST")[-1] if "POST" in op_type else op_type.split("GET")[-1]
        url = self.render_template(step["请求地址"], case_data)
        headers = self.render_template(step.get("请求头", {}), case_data)
        req_json = self.render_template(step.get("请求数据"), case_data)
        if method == "POST":
            resp = self.http.send_post(url, json=req_json, headers=headers)
        elif method == "GET":
            resp = self.http.send_get(url, params=req_json, headers=headers)
        self.resp_cache["last_response"] = resp.json()
        return resp

    def do_extract(self, step, case_data):
        expr = self.render_template(step["表达式"], case_data)
        var_name = step["变量名"]
        last_resp = self.resp_cache.get("last_response")
        res = jsonpath.jsonpath(last_resp, expr)
        if res and len(res) > 0:
            self.gc.set_value(var_name, res[0])

    def do_assert_equal(self, step, case_data):
        expect = self.render_template(step["期望结果"], case_data)
        actual = self.render_template(step["实际结果"], case_data)
        assert_equal(expect, actual)