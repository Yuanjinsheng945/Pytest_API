#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""运行公开 EasyBank Sandbox API 测试并生成 HTML 报告。"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
REPORT = ROOT / "report" / "sandbox_test_report.html"


def main():
    env = os.environ.copy()
    env["PYTHONPATH"] = str(ROOT)
    cmd = [
        str(VENV_PY), "-m", "pytest", "-q",
        "--html", str(REPORT),
        "--self-contained-html",
        str(ROOT / "test_case" / "Sandbox"),
    ]
    code = subprocess.call(cmd, cwd=str(ROOT), env=env)
    print(f"\n报告: {REPORT}")
    return code


if __name__ == "__main__":
    sys.exit(main())
