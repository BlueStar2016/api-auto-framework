from pages.base_page import BasePage


class PlmPage(BasePage):
    def fetch_plm_models(self):
        """前置动作：拉取PLM品牌型号，存入全局上下文"""
        url = self.base_url + self.env["plm_prefix"]
        token = self.gc.get_value("token")
        headers = {"Authorization": token}
        resp = self.http.send_get(url, headers=headers)
        resp.raise_for_status()
        model_list = resp.json()
        self.gc.set_value("plm_model_list", model_list)
        return model_list