# Pytest_API
> 基于 pytest + YAML 数据驱动的银行接口自动化测试框架，包含本地模拟银行和公开 Sandbox 两套套件。

## 技术栈
Python 3.12 / pytest / allure-pytest / pytest-html / requests /
  jsonpath / PyYAML / Jenkins

## 目录结构
  mock_bank/     本地模拟银行服务（标准库实现，无需 Docker）
  data/Bank/     YAML 测试用例数据
  test_case/     测试脚本
  run_local.py   一键运行本地套件
  run_sandbox.py 一键运行公开 Sandbox 套件

## 环境准备
python -m venv .venv
  .venv\Scripts\python.exe -m pip install -r requirements.txt
  注意：原版 requirements 未锁定版本，实际使用 pydantic<2 等兼容组合

## 运行方式
.venv\Scripts\python.exe run_local.py
  .venv\Scripts\python.exe run_sandbox.py

## 测试结果
本地套件：11 条用例通过，报告 report/bank_test_report.html
  Sandbox 套件：3 条用例通过，报告 report/sandbox_test_report.html

## 项目来源
基于 yushaoqi/PytestAutoApi 二次开发，新增本地银行服务与公开 Sandbox 测试
