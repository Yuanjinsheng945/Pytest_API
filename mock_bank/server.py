#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""本地_mock银行接口服务：替代 bank-test-platform 的 Docker 依赖。

仅使用 Python 标准库，启动后监听 127.0.0.1:5001。
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

LOCK = threading.Lock()

ACCOUNTS = [
    {"id": "ACC001", "name": "工资卡", "balance": 15000.0, "currency": "CNY"},
    {"id": "ACC002", "name": "日常储蓄", "balance": 3000.0, "currency": "CNY"},
    {"id": "ACC003", "name": "投资账户", "balance": 0.0, "currency": "CNY"},
]

CARDS = [
    {"id": "CARD001", "type": "借记卡", "accountId": "ACC001", "status": "ACTIVE"},
    {"id": "CARD002", "type": "信用卡", "accountId": "ACC002", "status": "ACTIVE"},
]

TRANSFERS = []


def _ok(data=None, message="success"):
    return {"code": 0, "message": message, "data": data}


def _fail(code, message):
    return {"code": code, "message": message, "data": None}


class BankHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _send(self, payload, status=200, cookie=False):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if cookie:
            self.send_header("Set-Cookie", "JSESSIONID=mock-session; Path=/")
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        length = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(length).decode("utf-8") if length else ""
        ctype = self.headers.get("Content-Type", "")
        if "application/json" in ctype:
            try:
                return json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                return {}
        return {k: v[0] for k, v in parse_qs(raw, keep_blank_values=True).items()}

    def _authed(self):
        return "mock-session" in self.headers.get("Cookie", "")

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/health":
            return self._send(_ok({"status": "UP"}))

        if not self._authed():
            return self._send(_fail(-2, "请先登录"))

        if path == "/api/user/info":
            return self._send(_ok({"username": "tester", "role": "QA"}))

        if path == "/api/accounts":
            return self._send(_ok([dict(a) for a in ACCOUNTS]))

        if path == "/api/cards":
            return self._send(_ok([dict(c) for c in CARDS]))

        if path == "/api/transfers":
            return self._send(_ok([dict(t) for t in TRANSFERS]))

        if path.startswith("/api/transfers/"):
            tid = path.rsplit("/", 1)[-1]
            for t in TRANSFERS:
                if t["transferId"] == tid:
                    return self._send(_ok(dict(t)))
            return self._send(_fail(-5, "转账记录不存在"))

        return self._send(_fail(-4, "接口不存在"), status=404)

    def do_POST(self):
        path = urlparse(self.path).path
        body = self._body()

        if path == "/api/auth/login":
            if body.get("username") == "tester" and body.get("password") == "123456":
                return self._send(_ok({"token": "mock-token", "username": "tester"}), cookie=True)
            return self._send(_fail(-1, "账号或密码错误"))

        if not self._authed():
            return self._send(_fail(-2, "请先登录"))

        if path == "/api/transfers":
            with LOCK:
                try:
                    amount = float(body.get("amount"))
                except (TypeError, ValueError):
                    return self._send(_fail(-3, "金额格式不合法"))
                if amount <= 0:
                    return self._send(_fail(-3, "金额必须大于0"))

                src = next((a for a in ACCOUNTS if a["id"] == body.get("fromAccount")), None)
                dst = next((a for a in ACCOUNTS if a["id"] == body.get("toAccount")), None)
                if src is None or dst is None:
                    return self._send(_fail(-4, "账户不存在"))
                if src["balance"] < amount:
                    return self._send(_fail(-6, "余额不足"))

                tid = "TR%06d" % (len(TRANSFERS) + 1)
                transfer = {
                    "transferId": tid,
                    "fromAccount": src["id"],
                    "toAccount": dst["id"],
                    "amount": amount,
                    "status": "SUCCESS",
                }
                src["balance"] = round(src["balance"] - amount, 2)
                dst["balance"] = round(dst["balance"] + amount, 2)
                TRANSFERS.append(transfer)
                return self._send(_ok(transfer))

        return self._send(_fail(-4, "接口不存在"), status=404)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 5001), BankHandler)
    print("Mock bank API listening on http://127.0.0.1:5001", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
