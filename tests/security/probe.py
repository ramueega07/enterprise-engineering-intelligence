"""HTTP probe run INSIDE a throwaway container on a chosen Compose network (stdlib only; fed via stdin).

    python - <json-request>

Request: {"url", "method", "headers": {..}, "body": str|null, "sse": bool, "timeout": float}
Prints one JSON line: {"ok", "status", "headers", "body", "events": [[elapsed_s, data], ...], "error"}.
"""

import http.client
import json
import sys
import time
import urllib.parse


def main() -> None:
    req = json.loads(sys.argv[1])
    url = urllib.parse.urlsplit(req["url"])
    out: dict[str, object] = {"ok": False}
    try:
        conn = http.client.HTTPConnection(url.hostname, url.port or 80, timeout=req.get("timeout", 5))
        body = req.get("body")
        conn.request(
            req.get("method", "GET"),
            url.path + (f"?{url.query}" if url.query else ""),
            body=body.encode() if body is not None else None,
            headers=req.get("headers", {}),
        )
        started = time.monotonic()
        resp = conn.getresponse()
        out["status"] = resp.status
        out["headers"] = [[k.lower(), v] for k, v in resp.getheaders()]
        if req.get("sse"):
            events = []
            while True:
                line = resp.readline()  # de-chunked by http.client
                if not line:
                    break
                if line.startswith(b"data:"):
                    events.append([round(time.monotonic() - started, 3), line[5:].strip().decode()])
            out["events"] = events
        else:
            out["body"] = resp.read().decode("utf-8", "replace")
        out["ok"] = True
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"
    print(json.dumps(out))


main()
