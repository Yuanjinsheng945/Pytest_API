#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""一键运行：启动本地银行服务 -> 执行接口自动化用例 -> 输出报告。"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
SERVER = ROOT / "mock_bank" / "server.py"
REPORT = ROOT / "report"
ALLURE_DIR = REPORT / "tmp"
HTML_REPORT = REPORT / "bank_test_report.html"


def wait_port(host="127.0.0.1", port=5001, timeout=15):
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def main():
    if not VENV_PY.exists():
        raise SystemExit("未找到虚拟环境，请先执行 python -m venv .venv 并安装依赖")

    REPORT.mkdir(exist_ok=True)
    server = subprocess.Popen(
        [str(VENV_PY), str(SERVER)],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        if not wait_port():
            raise SystemExit("本地银行服务启动失败（端口 5001 不可用）")
        print("[1/2] 本地银行服务已启动: http://127.0.0.1:5001")

        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT)
        cmd = [
            str(VENV_PY), "-m", "pytest", "-q",
            "--alluredir", str(ALLURE_DIR),
            "--clean-alluredir",
            "--html", str(HTML_REPORT),
            "--self-contained-html",
            str(ROOT / "test_case" / "Bank"),
        ]
        print("[2/2] 开始执行银行接口用例 ...")
        code = subprocess.call(cmd, cwd=str(ROOT), env=env)
        print(f"\n执行结束，退出码: {code}")
        print(f"HTML 报告: {HTML_REPORT}")
        print(f"Allure 结果目录: {ALLURE_DIR}")
        return code
    finally:
        server.terminate()
        try:
            server.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()


if __name__ == "__main__":
    sys.exit(main())
