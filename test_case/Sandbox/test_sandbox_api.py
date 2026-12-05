#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""对 EasyBank 公开 Sandbox API 的真实接口测试（无需鉴权，数据每日重置）。

注意：Sandbox 为共享环境，有用量上限；本模块所有创建操作都在 finally 中清理。
"""
import uuid

import pytest
import requests

BASE = "https://sandbox-api.bank.easyitlab.tech"
TIMEOUT = 20


@pytest.fixture(scope="module")
def api():
    session = requests.Session()

    def call(method, path, **kwargs):
        kwargs.setdefault("timeout", TIMEOUT)
        return session.request(method, BASE + path, **kwargs)

    return call


def _suffix():
    return uuid.uuid4().hex[:8]


def test_list_employees(api):
    """查询员工列表：验证接口可用与响应结构。"""
    resp = api("GET", "/employees")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_employee_crud(api):
    """员工完整 CRUD：创建 -> 修改 -> 查询 -> 删除，并保证清理。"""
    suffix = _suffix()
    email = f"qa_{suffix}@example.test"
    created = api("POST", "/employees", json={"email": email, "full_name": f"QA {suffix}"})
    assert created.status_code == 200, created.text
    employee = created.json()
    emp_id = employee["id"]
    assert employee["email"] == email

    try:
        updated = api(
            "PATCH",
            f"/employees/{emp_id}",
            json={"email": email, "full_name": "Updated QA"},
        )
        assert updated.status_code == 200, updated.text
        assert updated.json()["full_name"] == "Updated QA"

        detail = api("GET", f"/employees/{emp_id}")
        assert detail.status_code == 200
        assert detail.json()["id"] == emp_id
    finally:
        deleted = api("DELETE", f"/employees/{emp_id}")
        assert deleted.status_code == 200, deleted.text


def test_client_account_ticket_flow(api):
    """银行业务链路：员工 -> 客户 -> 账户 -> 工单 -> 消息，最后逆序清理。"""
    suffix = _suffix()
    email = f"qa_{suffix}@example.test"
    emp = api("POST", "/employees", json={"email": email, "full_name": f"QA {suffix}"})
    assert emp.status_code == 200, emp.text
    emp_id = emp.json()["id"]

    client_id = None
    ticket_id = None
    account_ids = []
    try:
        client = api(
            "POST",
            "/clients",
            json={
                "employee_id": emp_id,
                "first_name": "QA",
                "last_name": suffix,
                "phone": f"+7900{suffix}",
                "email": f"client_{suffix}@example.test",
            },
        )
        assert client.status_code == 200, client.text
        client_id = client.json()["id"]

        accounts = api("GET", f"/clients/{client_id}/accounts")
        assert accounts.status_code == 200
        assert isinstance(accounts.json(), list)
        account_ids = [a["id"] for a in accounts.json()]

        ticket = api(
            "POST",
            f"/clients/{client_id}/tickets",
            json={
                "subject": f"自动化工单 {suffix}",
                "description": "接口自动化回归验证",
                "priority": "MEDIUM",
                "category": "ACCOUNT",
            },
        )
        assert ticket.status_code == 200, ticket.text
        ticket_id = ticket.json()["id"]

        status = api("PATCH", f"/tickets/{ticket_id}/status", json={"status": "IN_REVIEW"})
        assert status.status_code == 200, status.text

        message = api("POST", f"/tickets/{ticket_id}/messages", json={"message": "自动化验证消息"})
        assert message.status_code == 200, message.text

        detail = api("GET", f"/tickets/{ticket_id}")
        assert detail.status_code == 200
        assert detail.json()["id"] == ticket_id
    finally:
        if ticket_id:
            api("DELETE", f"/tickets/{ticket_id}")
        for aid in account_ids:
            api("DELETE", f"/accounts/{aid}")
        if client_id:
            api("DELETE", f"/clients/{client_id}")
        api("DELETE", f"/employees/{emp_id}")
