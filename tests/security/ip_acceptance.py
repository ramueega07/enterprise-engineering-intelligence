# ruff: noqa: S603, S607 -- test harness: fixed argv lists calling the docker CLI and this repo's own script
"""D32-A1 forwarding-layer acceptance tests IP-1 to IP-12 (architecture §2.7.1) against the running Compose stack.

Prerequisites: `docker compose up -d --wait` with EEIP_DIAGNOSTICS_ENABLED=true for the api service.
Run from the repository root with any Python >= 3.12 (stdlib only):

    python tests/security/ip_acceptance.py [--skip-rotation]

IP-10 performs a REAL marker rotation with infrastructure/scripts/generate_env.py (it rewrites .env and recreates
the web and ingress containers), following the runbook order. Marker values are never printed.
Probes run in throwaway containers of the pinned Python image on the edge, app and internal networks.
"""

from __future__ import annotations

import argparse
import json
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBE = (Path(__file__).parent / "probe.py").read_text(encoding="utf-8")
PY_IMAGE = "python:3.14.10-slim-trixie@sha256:22eafb370920ad8b429e0aec3fff433e0669968519f5d60469d83729c138b28b"
PROJECT = "eeip"
EDGE_CLIENT, APP_CLIENT, INTERNAL_CLIENT = "10.201.0.50", "10.202.0.60", "10.203.0.70"
WEB_INTERNAL = "10.203.0.10"
DIAG = "/api/v1/_diag/client-ip"
SPOOF = {"X-Forwarded-For": "203.0.113.66", "X-Real-IP": "203.0.113.67", "Forwarded": "for=203.0.113.68"}

results: list[tuple[str, bool, str]] = []
# Logs of containers that are recreated during IP-9/IP-10 are captured before recreation, so IP-8 covers them too.
log_snapshots: dict[str, list[str]] = {"ingress": [], "web": [], "api": []}


def service_logs(service: str) -> str:
    logs = subprocess.run(
        ["docker", "compose", "logs", "--no-color", service], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return logs.stdout + logs.stderr


def record(test: str, ok: bool, evidence: str) -> None:
    results.append((test, ok, evidence))
    print(f"{'PASS' if ok else 'FAIL'} | {test} | {evidence}", flush=True)


def env_values() -> dict[str, str]:
    values = {}
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            values[k] = v
    return values


def compose(*args: str, env: dict[str, str] | None = None) -> None:
    import os

    for service in ("ingress", "web"):
        if service in args:
            log_snapshots[service].append(service_logs(service))
    subprocess.run(
        ["docker", "compose", *args], cwd=ROOT, check=True, capture_output=True, env={**os.environ, **(env or {})}
    )


def probe(
    network: str,
    ip: str,
    url: str,
    *,
    method: str = "GET",
    headers: dict[str, str] | None = None,
    body: str | None = None,
    sse: bool = False,
    timeout: float = 5,
) -> dict:
    request = json.dumps(
        {"url": url, "method": method, "headers": headers or {}, "body": body, "sse": sse, "timeout": timeout}
    )
    proc = subprocess.run(
        [
            "docker",
            "run",
            "--rm",
            "-i",
            "--network",
            f"{PROJECT}_{network}",
            "--ip",
            ip,
            PY_IMAGE,
            "python",
            "-",
            request,
        ],
        input=PROBE,
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return json.loads(proc.stdout.strip().splitlines()[-1])
    except IndexError, json.JSONDecodeError:
        return {"ok": False, "error": f"probe failed: rc={proc.returncode} {proc.stderr.strip()[-200:]}"}


def diag(result: dict) -> dict:
    return json.loads(result["body"]) if result.get("ok") and result.get("status") == 200 else {}


def no_marker_in_response(result: dict, markers: list[str]) -> bool:
    names = {k for k, _ in result.get("headers", [])}
    text = json.dumps(result)
    return "x-eeip-ingress-token" not in names and not any(m and m in text for m in markers)


def run_core(markers: list[str], via_ingress: str) -> None:
    # IP-1
    r = probe("edge", EDGE_CLIENT, via_ingress + DIAG)
    d = diag(r)
    record("IP-1 client on edge -> ingress", d.get("client_ip") == EDGE_CLIENT, f"resolved={d.get('client_ip')}")
    responses = [r]

    # IP-2
    r = probe("edge", EDGE_CLIENT, via_ingress + DIAG, headers=SPOOF)
    d = diag(r)
    responses.append(r)
    seen = [d.get("x_forwarded_for"), d.get("x_real_ip"), d.get("forwarded")]
    ok = d.get("client_ip") == EDGE_CLIENT and d.get("x_forwarded_for") == EDGE_CLIENT and seen[1:] == [None, None]
    record("IP-2 spoofed XFF/X-Real-IP/Forwarded", ok, f"resolved={d.get('client_ip')} api_saw={seen}")

    # IP-3
    for label, marker in (("forged 64-char", "f" * 64), ("empty", "")):
        r = probe("edge", EDGE_CLIENT, via_ingress + DIAG, headers={**SPOOF, "X-EEIP-Ingress-Token": marker})
        d = diag(r)
        responses.append(r)
        ok = d.get("client_ip") == EDGE_CLIENT and d.get("ingress_marker_present") is False
        record(
            f"IP-3 {label} marker from client",
            ok,
            f"resolved={d.get('client_ip')} marker_reached_api={d.get('ingress_marker_present')}",
        )

    # IP-11 SSE through ingress -> Next.js -> FastAPI
    r = probe("edge", EDGE_CLIENT, via_ingress + "/api/v1/_diag/sse?count=5&interval=1", sse=True, timeout=30)
    responses.append(r)
    headers = dict(r.get("headers", []))
    times = [t for t, _ in r.get("events", [])]
    incremental = len(times) == 5 and times[-1] - times[0] >= 3.5
    ok = (
        incremental
        and headers.get("content-type", "").startswith("text/event-stream")
        and headers.get("cache-control") == "private, no-store, no-transform"
    )
    record(
        "IP-11 SSE incremental through the forwarding layer",
        ok,
        f"arrivals_s={times} content-type={headers.get('content-type')} cache-control={headers.get('cache-control')}"
        f" x-accel-buffering={headers.get('x-accel-buffering')}",
    )

    # IP-12 cookies, CSRF header and POST body
    import hashlib

    sha = lambda s: hashlib.sha256(s.encode()).hexdigest()  # noqa: E731
    cookie, csrf, body = "eeip_session=abc123; other=x", "csrf-token-value", '{"q":"m1"}'
    r = probe(
        "edge",
        EDGE_CLIENT,
        via_ingress + DIAG,
        method="POST",
        body=body,
        headers={"Cookie": cookie, "X-CSRF-Token": csrf, "Content-Type": "application/json"},
    )
    d = diag(r)
    responses.append(r)
    ok = (
        d.get("method") == "POST"
        and d.get("cookie_sha256") == sha(cookie)
        and d.get("csrf_sha256") == sha(csrf)
        and d.get("body_sha256") == sha(body)
    )
    record(
        "IP-12 cookies, CSRF header and POST body forwarded unchanged",
        ok,
        f"method={d.get('method')} cookie_match={d.get('cookie_sha256') == sha(cookie)} "
        f"csrf_match={d.get('csrf_sha256') == sha(csrf)} body_match={d.get('body_sha256') == sha(body)}",
    )

    # IP-4 (over every response collected above)
    record(
        "IP-4 no marker in any response",
        all(no_marker_in_response(x, markers) for x in responses),
        f"{len(responses)} responses checked (headers and bodies)",
    )

    # IP-5 direct access is impossible
    attempts = {
        "edge->web:3000": probe("edge", EDGE_CLIENT, "http://web:3000/", timeout=3),
        "edge->api:8000": probe("edge", EDGE_CLIENT, "http://api:8000/healthz", timeout=3),
        "edge->10.202.0.10:3000": probe("edge", EDGE_CLIENT, "http://10.202.0.10:3000/", timeout=3),
        "edge->10.203.0.20:8000": probe("edge", EDGE_CLIENT, "http://10.203.0.20:8000/healthz", timeout=3),
        "app->api:8000": probe("app", APP_CLIENT, "http://api:8000/healthz", timeout=3),
        "app->10.203.0.20:8000": probe("app", APP_CLIENT, "http://10.203.0.20:8000/healthz", timeout=3),
    }
    host = {}
    for port in (3000, 8000):
        with socket.socket() as s:
            s.settimeout(2)
            host[f"host->127.0.0.1:{port}"] = s.connect_ex(("127.0.0.1", port)) != 0
    unreachable = {k: not v.get("ok") for k, v in attempts.items()} | host
    detail = {
        k: (v.get("error", "")[:40] if not v.get("ok") else f"REACHED {v.get('status')}") for k, v in attempts.items()
    }
    record(
        "IP-5 web/api unreachable except through the ingress",
        all(unreachable.values()),
        json.dumps(detail | {k: "refused" if v else "REACHED" for k, v in host.items()}),
    )

    # IP-6 app-network workload bypassing the ingress
    for label, extra in (
        ("no marker", {}),
        ("wrong marker, correct length", {"X-EEIP-Ingress-Token": "w" * len(markers[0])}),
    ):
        d = diag(probe("app", APP_CLIENT, "http://web:3000" + DIAG, headers={**SPOOF, **extra}))
        ok = d.get("client_ip") == WEB_INTERNAL and d.get("x_forwarded_for") is None
        record(
            f"IP-6 app workload -> Next.js, {label}",
            ok,
            f"resolved={d.get('client_ip')} xff_at_api={d.get('x_forwarded_for')}",
        )

    # IP-7 internal workload -> FastAPI directly
    d = diag(probe("internal", INTERNAL_CLIENT, "http://api:8000" + DIAG, headers=SPOOF))
    record(
        "IP-7 internal workload -> FastAPI with spoofed headers",
        d.get("client_ip") == INTERNAL_CLIENT,
        f"resolved={d.get('client_ip')}",
    )


def direct_with_marker(marker: str) -> str | None:
    """App-network request straight to Next.js with the given marker: returns the client IP FastAPI resolved."""
    d = diag(
        probe(
            "app",
            APP_CLIENT,
            "http://web:3000" + DIAG,
            headers={"X-Forwarded-For": "198.51.100.7", "X-EEIP-Ingress-Token": marker},
        )
    )
    return d.get("client_ip")


def wait_healthy(service: str) -> None:
    compose("up", "-d", "--no-deps", "--wait", service)


def run_ip9(via_ingress: str) -> None:
    short = "s" * 16
    compose("up", "-d", "--no-deps", "--wait", "web", env={"EEIP_INGRESS_TOKEN": short})
    try:
        d = diag(probe("edge", EDGE_CLIENT, via_ingress + DIAG))
        record(
            "IP-9 Next.js with a 16-byte configured token fails closed",
            d.get("client_ip") == WEB_INTERNAL,
            f"resolved={d.get('client_ip')} (Next.js address = forwarding headers dropped)",
        )
        record(
            "IP-9b the 16-byte token itself is not accepted",
            direct_with_marker(short) == WEB_INTERNAL,
            "direct request with the short token: forwarding headers dropped",
        )
    finally:
        wait_healthy("web")  # back to the configured token from .env


def run_ip10(via_ingress: str) -> list[str]:
    gen = [sys.executable, "-I", str(ROOT / "infrastructure/scripts/generate_env.py")]
    old = env_values()["EEIP_INGRESS_TOKEN"]
    subprocess.run([*gen, "--rotate-ingress-token"], check=True, capture_output=True)
    new = env_values()["EEIP_INGRESS_TOKEN"]
    # Step 1: Next.js accepts both (current=new, previous=old); the ingress still sends the old token.
    wait_healthy("web")
    a = diag(probe("edge", EDGE_CLIENT, via_ingress + DIAG)).get("client_ip")
    b_old, b_new = direct_with_marker(old), direct_with_marker(new)
    record("IP-10 window: ingress still on previous token", a == EDGE_CLIENT, f"resolved={a}")
    record(
        "IP-10 window: previous and current both accepted",
        b_old == "198.51.100.7" and b_new == "198.51.100.7",
        f"previous->{b_old} current->{b_new}",
    )
    # Step 2: the ingress switches to the new token.
    wait_healthy("ingress")
    c = diag(probe("edge", EDGE_CLIENT, via_ingress + DIAG)).get("client_ip")
    record("IP-10 window: ingress on current token", c == EDGE_CLIENT, f"resolved={c}")
    # Step 3: end of window: only the current token.
    subprocess.run([*gen, "--end-rotation"], check=True, capture_output=True)
    wait_healthy("web")
    e_old, e_new = direct_with_marker(old), direct_with_marker(new)
    f = diag(probe("edge", EDGE_CLIENT, via_ingress + DIAG)).get("client_ip")
    record(
        "IP-10 after window: previous rejected, current accepted",
        e_old == WEB_INTERNAL and e_new == "198.51.100.7" and f == EDGE_CLIENT,
        f"previous->{e_old} current->{e_new} via_ingress->{f}",
    )
    return [old, new]


def run_ip8(markers: list[str]) -> None:
    counts = {}
    for service in ("ingress", "web", "api"):
        texts = [*log_snapshots[service], service_logs(service)]
        counts[service] = sum(t.count(m) for t in texts for m in markers if m)
        counts[f"{service}_containers"] = len(texts)
        counts[f"{service}_lines"] = sum(len(t.splitlines()) for t in texts)
    ok = all(v == 0 for k, v in counts.items() if k in ("ingress", "web", "api"))
    record("IP-8 marker values in ingress/Next.js/FastAPI logs", ok, json.dumps(counts))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-rotation", action="store_true")
    args = parser.parse_args()
    via_ingress = "http://ingress:8080"
    markers = [env_values()["EEIP_INGRESS_TOKEN"]]
    if not diag(probe("edge", EDGE_CLIENT, via_ingress + DIAG)):
        print("diagnostics endpoint unavailable: start the api with EEIP_DIAGNOSTICS_ENABLED=true", file=sys.stderr)
        return 2
    run_core(markers, via_ingress)
    run_ip9(via_ingress)
    if not args.skip_rotation:
        markers = run_ip10(via_ingress)
    time.sleep(1)
    run_ip8(markers)
    passed = sum(ok for _, ok, _ in results)
    print(f"SUMMARY | {passed}/{len(results)} passed", flush=True)
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
