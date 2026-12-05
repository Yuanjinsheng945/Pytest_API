#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""银行转账模块接口测试：含业务依赖与异常场景。"""
import allure
import pytest
from utils.read_files_tools.get_yaml_data_analysis import GetTestCase
from utils.assertion.assert_control import Assert
from utils.requests_tool.request_control import RequestControl
from utils.read_files_tools.regular_control import regular
from utils.requests_tool.teardown_control import TearDownHandler

case_id = [
    'bank_transfer_01',
    'bank_transfer_02',
    'bank_transfer_03',
    'bank_transfer_detail_01',
]
TestData = GetTestCase.case_data(case_id)
re_data = regular(str(TestData))


@allure.epic("银行接口自动化测试")
@allure.feature("转账模块")
class TestBankTransfer:

    @allure.story("转账业务")
    @pytest.mark.parametrize('in_data', eval(re_data), ids=[i['detail'] for i in TestData])
    def test_bank_transfer(self, in_data, case_skip):
        res = RequestControl(in_data).http_request()
        TearDownHandler(res).teardown_handle()
        Assert(in_data['assert_data']).assert_equality(
            response_data=res.response_data,
            sql_data=res.sql_data,
            status_code=res.status_code
        )
