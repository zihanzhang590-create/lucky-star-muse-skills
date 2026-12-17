#!/usr/bin/env python3
"""Talk to a local DeepSeek Harness (DSH) over Tailscale Serve.

Auth: the DSH launch token lives in Muse's Secure Vault as
custom.deepseek-harness (query_param:token). This helper exchanges it at
/connect?interactions=none for a v2 operator cookie, then calls the API
with that cookie. Cookie and token values are never printed or stored.

Usage:
  dsh.py check            # verify auth + reachability
  dsh.py get <path>       # GET an API path, print status and body (truncated)
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request
import uuid

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import url_with_surrogate_query_param  # noqa: E402

HOST = os.environ.get("DSH_HOST", "your-pc.your-tailnet.ts.net")
BASE = f"https://{HOST}"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def opener():
    proxy = os.environ["HTTPS_PROXY"].rsplit(":", 1)[0] + ":3130"
    return urllib.request.build_opener(
        urllib.request.ProxyHandler({"https": proxy}), NoRedirect()
    )


COOKIE_FILE = os.path.join(os.path.dirname(__file__), "..", "cookie-cache.json")


def authenticate_cached(op, force=False):
    """Reuse the operator cookie across DSH restarts (valid ~30 days).

    Falls back to exchanging the vault token only when no cache exists or
    the cached cookie is rejected. Cache file is chmod 600, never printed.
    """
    if not force and os.path.exists(COOKIE_FILE):
        try:
            cached = json.load(open(COOKIE_FILE)).get("cookie", "")
        except Exception:
            cached = ""
        if cached:
            code, _ = get(op, "/api/remote.mux", cached)
            if code != 401:
                return 302, cached
    status, pair = authenticate(op)
    if pair:
        with open(COOKIE_FILE, "w") as f:
            json.dump({"cookie": pair, "saved_at": int(time.time())}, f)
        os.chmod(COOKIE_FILE, 0o600)
    return status, pair


def authenticate(op):
    url = url_with_surrogate_query_param(
        f"{BASE}/connect?interactions=none",
        "custom.deepseek-harness",
        allowed_hosts=[HOST],
    )
    req = urllib.request.Request(url)
    try:
        resp = op.open(req, timeout=30)
        status, headers = resp.status, resp.headers
        resp.read()
    except urllib.error.HTTPError as e:
        status, headers = e.code, e.headers
        e.read()
    cookie = headers.get("Set-Cookie", "")
    pair = cookie.split(";", 1)[0].strip()
    return status, pair


def get(op, path, cookie):
    req = urllib.request.Request(f"{BASE}{path}")
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        resp = op.open(req, timeout=30)
        return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def rpc(op, cookie, method, args):
    body = json.dumps({
        "type": "client-request",
        "rpcId": uuid.uuid4().hex,
        "method": method,
        "payload": {"args": args},
    }).encode()
    req = urllib.request.Request(f"{BASE}/api/{method}", data=body)
    req.add_header("Content-Type", "application/json")
    req.add_header("Cookie", cookie)
    try:
        resp = op.open(req, timeout=60)
        data = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{method}: HTTP {e.code} {e.read()[:300]!r}")
    result = data.get("result", {})
    if not result.get("ok"):
        raise RuntimeError(f"{method}: {result.get('error')}")
    return result.get("value", {})


SESSION_FILE = os.path.join(os.path.dirname(__file__), "..", "session.json")


def send(op, cookie, text):
    session_id = None
    if os.path.exists(SESSION_FILE):
        session_id = json.load(open(SESSION_FILE)).get("sessionId")
    if not session_id:
        value = rpc(op, cookie, "session/create", {"request": {}})
        session_id = value["sessionId"]
        json.dump({"sessionId": session_id}, open(SESSION_FILE, "w"))
        print(f"created session {session_id}")
    state = rpc(op, cookie, "session/state", {"request": {"sessionId": session_id}})
    after = state.get("cursor", 0)
    rpc(op, cookie, "session/prompt", {"request": {
        "requestId": uuid.uuid4().hex,
        "sessionId": session_id,
        "mode": "queue",
        "content": [{"type": "text", "text": text}],
    }})
    deadline = time.time() + 600
    while time.time() < deadline:
        value = rpc(op, cookie, "session/wait", {"request": {
            "sessionId": session_id, "timeoutMs": 55000, "afterSeq": after,
        }})
        reason = value.get("reason")
        if reason == "timeout":
            continue
        records = value.get("output", {}).get("records", [])
        texts = []
        for rec in sorted(records, key=lambda r: r.get("event", {}).get("seq", 0)):
            event = rec.get("event", {})
            if event.get("type") == "assistant/message":
                content = event.get("data", {}).get("message", {}).get("content", [])
                texts.extend(b.get("text", "") for b in content if b.get("type") == "text")
        print(f"reason: {reason}")
        print("".join(texts) or "(no assistant text)")
        return 0 if reason == "idle" else 1
    print("timed out waiting for DSH reply")
    return 1


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    op = opener()
    status, cookie = authenticate_cached(op)
    print(f"connect: HTTP {status}, cookie issued: {bool(cookie)}")
    if not cookie:
        print("auth failed: no cookie. Token may be stale (DSH restarted?).")
        return 1
    if cmd == "check":
        code, body = get(op, "/api/remote.mux", cookie)
        print(f"GET /api/remote.mux: HTTP {code}")
        print(body[:500])
        return 0
    if cmd == "get" and len(sys.argv) > 2:
        code, body = get(op, sys.argv[2], cookie)
        print(f"GET {sys.argv[2]}: HTTP {code}")
        print(body[:4000])
        return 0
    if cmd == "send":
        return send(op, cookie, sys.stdin.read())
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
