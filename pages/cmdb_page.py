# cmdb_page.py
from pages.base_page import BasePage


class CmdbPage(BasePage):
    def fetch_cmdb_enum(self):
        url = self.base_url + self.env["cmdb_prefix"] + "enum"
        token = self.gc.get_value("token")
        headers = {"Authorization": token}
        resp = self.http.send_get(url, headers=headers)
        enum_data = resp.json()
        self.gc.set_value("cmdb_enum", enum_data)
        return enum_data