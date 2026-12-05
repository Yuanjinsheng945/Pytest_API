#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""银行认证模块接口测试：基于 PytestAutoApi 的 YAML 数据驱动。"""
import allure
import pytest
from utils.read_files_tools.get_yaml_data_analysis import GetTestCase
from utils.assertion.assert_control import Assert
from utils.requests_tool.request_control import RequestControl
from utils.read_files_tools.regular_control import regular
from utils.requests_tool.teardown_control import TearDownHandler

case_id = ['bank_login_01', 'bank_login_02', 'bank_login_03', 'bank_login_04']
TestData = GetTestCase.case_data(case_id)
re_data = regular(str(TestData))


@allure.epic("银行接口自动化测试")
@allure.feature("认证模块")
class TestBankLogin:

    @allure.story("登录接口")
    @pytest.mark.parametrize('in_data', eval(re_data), ids=[i['detail'] for i in TestData])
    def test_bank_login(self, in_data, case_skip):
        res = RequestControl(in_data).http_request()
        TearDownHandler(res).teardown_handle()
        Assert(in_data['assert_data']).assert_equality(
            response_data=res.response_data,
            sql_data=res.sql_data,
            status_code=res.status_code
        )


if __name__ == '__main__':
    pytest.main(['test_bank_login.py', '-s'])
