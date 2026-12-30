"""One private iPhone trial. Local preparation and temporary Serve are separate operations."""

from __future__ import annotations

import base64
import http.client
import io
import json
import os
from pathlib import Path
import re
import secrets
import socket
import ssl
import subprocess
import sys
import threading
import time

from fastapi import Request, Response

from app.file_persistence import atomic_create_bytes, atomic_create_text, atomic_write_json
from scripts.camino_c02b_t043_control import _funnel_enabled
from scripts.camino_service_control import TAILSCALE
from .lab import BASE, REMOTE, STATIC, WEB, create_lab
from .receiver import Receiver, encode, digest

ROOT = Path.home() / "Library/Application Support/PythonMF/CaminoRecorderLab"
PROJECT = Path(__file__).resolve().parents[2]
PORT = 8786
HTTPS = "8445"
PROXY = f"http://127.0.0.1:{PORT}"
CONFIRMATION = "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."
CARD = "Camino – zkouška na iPhonu.html"
DAY = 86400


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _path(run):
    check(re.fullmatch(r"[a-z0-9-]{8,48}", run), "Invalid trial name")
    path = ROOT / run
    for p in (ROOT, path):
        check(p.resolve() == p, "Foreign path")
        if p.exists():
            check(
                p.is_dir() and p.stat().st_uid == os.getuid() and not p.stat().st_mode & 0o077,
                "Private directory required",
            )
    return path


def _query(*args):
    raw = subprocess.run(
        [TAILSCALE, *args, "--json"],
        env={**os.environ, "TAILSCALE_BE_CLI": "1"},
        capture_output=True,
        timeout=10,
        check=True,
    )
    return json.loads(raw.stdout)


def _routes(*, starting=None):
    s = _query("serve", "status")
    f = _query("funnel", "status")
    # The foreground CLI can register between the two read-only snapshots.
    # Only the exact baseline -> owned route transition permits a fresh pair.
    if (
        starting is not None
        and isinstance(s, dict)
        and isinstance(f, dict)
        and not _funnel_enabled(s)
        and not _funnel_enabled(f)
        and digest(encode(s)) == starting["baseline"]
        and _ours(f, starting)
    ):
        check(_routes() == f, "Unstable Serve session")
        return f
    check(isinstance(s, dict) and s == f and not _funnel_enabled(s), "Private Serve required")
    return s


def _network():
    device = _query("status")
    me = device["Self"]
    origin = "https://" + me["DNSName"].rstrip(".") + ":" + HTTPS
    login = device["User"][str(me["UserID"])]["LoginName"]
    check(
        device["BackendState"] == "Running"
        and me["Online"]
        and not me.get("Tags")
        and re.fullmatch(REMOTE, origin)
        and login
        and login.isascii(),
        "Owner identity unavailable",
    )
    check(
        any(
            p.get("OS") == "iOS" and p.get("UserID") == me["UserID"] and not p.get("Tags")
            for p in device["Peer"].values()
        ),
        "Owner iPhone missing",
    )
    network = _routes()
    check(
        "Foreground" not in network
        and HTTPS not in network["TCP"]
        and not any(k.endswith(":" + HTTPS) for k in network["Web"])
        and not re.search(rf":{PORT}(?:/|\"|$)", json.dumps(network)),
        "Trial route already in use",
    )
    return dict(origin=origin, login=login, baseline=digest(encode(network)))


def _ours(routes, plan):
    # A foreground Serve session must be the only addition to the complete baseline.
    config = dict(routes)
    fg = config.pop("Foreground", {})
    if len(fg) != 1 or digest(encode(config)) != plan["baseline"]:
        return False
    endpoint = plan["origin"].split("//")[1]
    return next(iter(fg.values())) == {
        "TCP": {HTTPS: {"HTTPS": True}},
        "Web": {endpoint: {"Handlers": {"/": {"Proxy": PROXY}}}},
    }


def _serve():
    return subprocess.Popen(
        [TAILSCALE, "serve", "--yes", "--https=" + HTTPS, PROXY],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def _trial_app(receiver, plan, owner, web, lease):
    app = create_lab(receiver, plan["origin"], owner, web=web)

    @app.middleware("http")
    async def restrict(request: Request, call_next):
        if time.time() >= lease["until"] or not request.url.path.startswith(BASE):
            return Response(status_code=404)
        if request.headers.getlist("tailscale-user-login") != [plan["login"]]:
            return Response(status_code=403)
        if not lease["enabled"] and request.method != "GET":
            return Response(status_code=403)
        return await call_next(request)

    return app


def _probe(plan, owner, identity, *, remote):
    hostname = plan["origin"].split("//")[1]

    def read(resource, auth=False):
        headers = {"Host": hostname}
        if remote:
            import certifi

            conn = http.client.HTTPSConnection(
                hostname, timeout=8, context=ssl.create_default_context(cafile=certifi.where())
            )
        else:
            conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=4)
            headers["Tailscale-User-Login"] = plan["login"]
        if auth:
            headers["Authorization"] = "Bearer " + owner
        try:
            conn.request("GET", BASE + resource, headers=headers)
            response = conn.getresponse()
            return response.status, response.read()
        finally:
            conn.close()

    for name in STATIC:
        status_code, body = read(name)
        check(status_code == 200 and digest(body) == plan["assets"][name], f"web-{status_code}")
    check(read("api/identity")[0] == 401, "Unprotected receiver")
    status_code, body = read("api/identity", True)
    check(status_code == 200 and json.loads(body) == identity, "Wrong archive")


def _card(plan, owner, until):
    import qrcode

    url = plan["origin"] + BASE
    buf = io.BytesIO()
    qrcode.make(url, box_size=8).save(buf, format="PNG")
    qr = base64.b64encode(buf.getvalue()).decode("ascii")
    end = time.strftime("%d. %m. %Y %H:%M %Z", time.localtime(until))
    return f"""<!doctype html><html lang="cs"><meta charset="utf-8">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>Camino · zkouška na iPhonu</title>
<style>body{{font:18px/1.5 system-ui;color:#143e38;background:#f8f6ee;max-width:620px;margin:4vh auto;padding:1em}}
img{{width:240px;display:block;margin:auto}}details{{padding:1em;background:white;border-radius:16px}}
summary{{cursor:pointer;font-weight:600}}code{{user-select:all;overflow-wrap:anywhere}}h1{{line-height:1.2}}</style>
<h1>Camino · zkouška na iPhonu</h1><p>Soukromá zkouška do {end}. Nech Mac zapnutý a připojený.</p>
<img alt="Soukromá adresa záznamníku bez kódu" src="data:image/png;base64,{qr}">
<ol><li>Na iPhonu zapni Tailscale a načti QR kód fotoaparátem.</li>
<li>V Safari vyber <b>Sdílet → Přidat na plochu</b>. Otevři novou ikonu ještě s připojením.</li>
<li>Vyčkej na <b>Rozhraní připravené bez sítě</b>. Zkus jen zkušební záběry bez osobních údajů.</li></ol>
<details><summary>Kód vlastníka pro „Odeslat na Mac“</summary>
<p><code>{owner}</code></p><p>Kód zkopíruj do telefonu až při přenosu. Tuto stránku ani kód nesdílej.</p></details>
<p>Po zkoušce zachovej export. Přijetí na Macu samo o sobě nezajišťuje zálohu.</p></html>"""


def _load(path):
    check(
        path.is_file()
        and not path.is_symlink()
        and path.stat().st_uid == os.getuid()
        and not path.stat().st_mode & 0o077,
        "Private trial file required",
    )
    return json.loads(path.read_bytes())


def _await(run, states, timeout):
    root = _path(run)
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if (root / "status.json").exists():
            state = _load(root / "status.json")
            if state["phase"] in (*states, "stopped", "failed"):
                return status(run)
        time.sleep(0.25)
    raise TimeoutError("Check this trial's status before any further action")


def _deadline(plan):
    now = time.time()
    limit = plan.get("not_after")
    if limit is None:
        return now + DAY
    check(type(limit) is int and limit > now, "Invalid or expired trial deadline")
    return min(limit, now + DAY)


def prepare(run, *, not_after=None):
    """Create one empty archive, reserve loopback and test it without publishing."""
    root = _path(run)
    if root.exists():
        if not_after is not None:
            check(_load(root / "plan.json").get("not_after") == not_after, "Different trial deadline")
        return status(run)
    plan = _network()
    if not_after is not None:
        plan["not_after"] = not_after
        _deadline(plan)
    with socket.socket() as test:
        test.bind(("127.0.0.1", PORT))
    ROOT.mkdir(mode=0o700, exist_ok=True)
    root.mkdir(mode=0o700)
    for name in ("archive", "web"):
        (root / name).mkdir(mode=0o700)
    plan["assets"] = {}
    for key, name in STATIC.items():
        data = (WEB / name).read_bytes()
        plan["assets"][key] = digest(data)
        atomic_create_bytes(root / "web" / name, data)
    plan["nonce"] = secrets.token_hex(16)
    atomic_create_bytes(root / "plan.json", encode(plan))
    env = {k: os.environ[k] for k in ("PATH", "HOME", "TMPDIR", "LANG") if k in os.environ}
    env["TAILSCALE_BE_CLI"] = "1"
    subprocess.Popen(
        [sys.executable, "-m", "camino.recorder.trial", run],
        cwd=PROJECT,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        env=env,
        start_new_session=True,
        umask=0o077,
    )
    return _await(run, ("local",), 30)


def status(run):
    root = _path(run)
    plan = _load(root / "plan.json")
    info = _load(root / "status.json")
    network = _routes()
    live = False
    if info["phase"] in ("local", "starting", "ready") and time.time() < info["until"]:
        conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=3)
        try:
            os.kill(info["pid"], 0)
            conn.request(
                "GET",
                BASE,
                headers={"Host": plan["origin"].split("//")[1], "Tailscale-User-Login": plan["login"]},
            )
            r = conn.getresponse()
            live = r.status == 200 and digest(r.read()) == plan["assets"][""]
        except (OSError, http.client.HTTPException):
            pass
        finally:
            conn.close()
    owned = live and _ours(network, plan)
    return {
        **info,
        "plan": digest(encode(plan)),
        "baseline": digest(encode(network)) == plan["baseline"],
        "loopback": live,
        "route_verified": owned,
        "approval_recorded": (root / "approval.json").exists(),
        "card_ready": live and owned and (root / CARD).is_file() and info["phase"] == "ready",
    }


def activate(run, *, expected_plan, confirmation):
    """Approve this exact prepared trial once. Never rerun a prior Serve request."""
    check(confirmation == CONFIRMATION, "Exact confirmation required")
    root = _path(run)
    plan = _load(root / "plan.json")
    check(digest(encode(plan)) == expected_plan, "Different trial")
    state = status(run)
    if state["approval_recorded"]:
        return state
    _deadline(plan)
    check(
        state["phase"] == "local"
        and state["loopback"]
        and not (root / "stop").exists()
        and all(plan[k] == v for k, v in _network().items()),
        "Trial changed",
    )
    atomic_create_bytes(root / "approval.json", encode({"plan": expected_plan, "expires": time.time() + 60}))
    return _await(run, ("ready",), 100)


def stop(run, *, expected_plan, confirmation):
    root = _path(run)
    check(
        confirmation == CONFIRMATION and digest(encode(_load(root / "plan.json"))) == expected_plan,
        "Confirm the owned trial",
    )
    if not (root / "stop").exists():
        atomic_create_text(root / "stop", "stop")
    return _await(run, (), 30)


def _worker(run):
    import uvicorn

    root = _path(run)
    plan = _load(root / "plan.json")
    lease = {"until": time.time(), "enabled": False}
    proc = server = thread = None
    error = "Interrupted"
    stage = "init"

    def record(phase, **extra):
        atomic_write_json(
            root / "status.json", {"phase": phase, "pid": os.getpid(), "until": int(lease["until"]), **extra}
        )

    # A repeated invocation must not replace the first worker's status.
    atomic_create_text(root / "worker", str(os.getpid()))
    try:
        lease["until"] = _deadline(plan)
        check(not any((root / "archive").iterdir()), "Empty archive required")
        receiver = Receiver(root / "archive")
        identity = receiver.identity()
        owner = secrets.token_urlsafe(24)
        app = _trial_app(receiver, plan, owner, root / "web", lease)
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=PORT,
            proxy_headers=False,
            access_log=False,
            log_level="error",
            ws="none",
        )
        server = uvicorn.Server(config)
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        for _ in range(100):
            if server.started or not thread.is_alive():
                break
            time.sleep(0.05)
        check(server.started, "Loopback unavailable")
        stage = "local_check"
        _probe(plan, owner, identity, remote=False)
        record("local")
        while time.time() < lease["until"] and not (root / "stop").exists():
            check(thread.is_alive(), "Listener stopped")
            if proc is not None:
                check(proc.poll() is None, "Serve stopped")
            elif (root / "approval.json").exists():
                stage = "approval"
                ticket = _load(root / "approval.json")
                check(
                    ticket["plan"] == digest(encode(plan))
                    and time.time() < ticket["expires"]
                    and all(plan[k] == v for k, v in _network().items()),
                    "Trial changed",
                )
                stage = "serve"
                lease["until"] = _deadline(plan)
                record("starting")
                proc = _serve()
                for _ in range(30):
                    if proc.poll() is not None or (root / "stop").exists() or time.time() >= lease["until"]:
                        break
                    routes = _routes(starting=plan)
                    if _ours(routes, plan):
                        break
                    check(digest(encode(routes)) == plan["baseline"], "Unexpected change")
                    time.sleep(0.5)
                check(proc.poll() is None and _ours(_routes(), plan), "Unverified Serve session")
                stage = "https"
                _probe(plan, owner, identity, remote=True)
                check(
                    _ours(_routes(), plan) and not (root / "stop").exists() and time.time() < lease["until"],
                    "Trial changed",
                )
                stage = "card"
                atomic_create_text(root / CARD, _card(plan, owner, lease["until"]))
                lease["enabled"] = True
                record("ready")
                stage = "active"
            time.sleep(0.5)
        stage = "stopped"
    except Exception as exc:
        error = type(exc).__name__
        if type(exc) is ValueError and (
            str(exc)
            in (
                "Unexpected change",
                "Unverified Serve session",
                "Unstable Serve session",
                "Private Serve required",
                "Unprotected receiver",
                "Wrong archive",
                "Listener stopped",
                "Serve stopped",
                "Invalid or expired trial deadline",
            )
            or re.fullmatch(r"web-[0-9]{3}", str(exc))
        ):
            error = str(exc)
    finally:
        lease["enabled"] = False
        lease["until"] = min(lease["until"], time.time())
        if proc is not None and proc.poll() is None:
            try:
                proc.terminate()  # only this foreground CLI, never reset or rewrite other Serve entries
                proc.wait(timeout=10)
            except (OSError, subprocess.TimeoutExpired) as exc:
                stage, error = "stop_serve", type(exc).__name__
        if server is not None:
            server.should_exit = True
        if thread is not None:
            thread.join(10)
        if stage == "stopped":
            record("stopped")
        else:
            record("failed", stage=stage, error=error)


if __name__ == "__main__":
    _worker(sys.argv[1])
