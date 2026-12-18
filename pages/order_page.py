from pages.base_page import BasePage


class OrderPage:
    # order_page.py
    class OrderPage(BasePage):
        def get_order_enum(self):
            url = self.base_url + self.env_conf["order_api_prefix"] + "enum"
            resp = self.req.get(url, headers={"Authorization": self.gc.get_var("token")})
            enum_data = resp.json()
            self.gc.set_var("order_enum", enum_data)
            return enum_data

    # cmdb_page.py 同理，拉取cmdb枚举存入 gc.set_var("cmdb_enum", xxx)