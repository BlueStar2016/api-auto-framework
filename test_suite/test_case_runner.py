import pytest
import yaml
import os
import allure
from core.step_executor import StepExecutor

def find_yaml_cases():
    case_root = "./testcases"
    case_files = []
    for root, _, files in os.walk(case_root):
        for f in files:
            if f.endswith(".yaml"):
                case_files.append(os.path.join(root, f))
    return case_files

@pytest.mark.parametrize("case_file", find_yaml_cases())
def test_run_yaml_case(case_file, preload_all_basic_data):
    gc = preload_all_basic_data
    executor = StepExecutor(gc)
    with open(case_file, "r", encoding="utf-8") as f:
        case = yaml.safe_load(f)
    base_cfg = case["基础配置"]
    allure.dynamic.title(base_cfg["用例标题"])
    allure.dynamic.feature(base_cfg["一级模块"])
    allure.dynamic.story(base_cfg["二级模块"])

    data_list = case.get("用例数据", [{}])
    for data_row in data_list:
        for step in case["用例步骤"]:
            executor.run_step(step, data_row)