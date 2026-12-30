"""Opt-in synthetic-only loopback lab. No production imports, discovery, proxy configuration or service control."""

from __future__ import annotations

import argparse
from contextlib import asynccontextmanager
import getpass
import hmac
from pathlib import Path
import re
import sqlite3
import tempfile
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from starlette.concurrency import run_in_threadpool

from camino.domain.revision_store import StoreConflict, StoreNotFound
from camino.film.closed_day import ClosedDayError
from camino.server.auth import RevocableTokenStore
from camino.server.media_store import DEFAULT_CHUNK_BYTES, MediaStoreError
from camino.server.viewer import CaminoViewer
from camino.server.viewer_media import ViewerMedia
from camino.server.viewer_worker import ViewerWorker
from .manifest import LIMIT, require
from .receiver import Receiver, Rejected

WEB = Path(__file__).with_name("web")
BASE = "/camino-record/"
STATIC = {
    "": "index.html",
    **{
        name: name
        for name in (
            "app.webmanifest",
            "app.js",
            "icon.svg",
            "apple-touch-icon.png",
            "screen.css",
            "day.js",
            "store.js",
            "transfer.js",
            "sha256.js",
            "sw.js",
        )
    },
}
LABEL = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
REMOTE = rf"https://{LABEL}\.{LABEL}\.ts\.net:8445"
LOCAL = r"http://127\.0\.0\.1:[0-9]{4,5}"


async def bounded(request, limit):
    length = request.headers.get("content-length", "")
    if not length.isdecimal() or not 0 < int(length) <= limit:
        raise Rejected("invalid", 413)
    data = bytearray()
    async for block in request.stream():
        if len(data) + len(block) > limit:
            raise Rejected("invalid", 413)
        data.extend(block)
    require(len(data) == int(length))
    return bytes(data)


def create_lab(receiver: Receiver, origin: str, owner: str, *, web: Path = WEB):
    require(re.fullmatch(REMOTE, origin) or re.fullmatch(LOCAL, origin))
    require(len(owner) >= 32 and owner.isascii() and owner.strip() == owner)
    readers = RevocableTokenStore(receiver.root / "lab-readers.sqlite")
    require(not readers.authenticate("Bearer " + owner))
    viewer = CaminoViewer(
        receiver.meta, receiver.media, ViewerMedia(receiver.root / "lab-previews"), readers, str(UUID(int=0))
    )
    worker = ViewerWorker(viewer, interval=15)

    @asynccontextmanager
    async def lifespan(app):
        worker.start()
        try:
            yield
        finally:
            worker.stop()

    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.viewer = viewer
    app.include_router(viewer.router())

    @app.middleware("http")
    async def restrict(request: Request, call_next):
        path = request.url.path
        if request.headers.get("host") != origin.split("//")[1]:
            return Response(status_code=403)
        if path.startswith(BASE + "api/"):
            if not hmac.compare_digest(
                request.headers.get("authorization", "").encode(), ("Bearer " + owner).encode()
            ):
                return JSONResponse({"error": "unauthorized"}, 401, headers={"Cache-Control": "no-store"})
            if request.headers.get("origin", origin if request.method == "GET" else "") != origin:
                return Response(status_code=403)
        response = await call_next(request)
        response.headers["Permissions-Policy"] = (
            "camera=(self), geolocation=(self), microphone=(self)"
            if path == BASE
            else "camera=(), geolocation=(), microphone=()"
        )
        if path.startswith(BASE):
            response.headers["Cache-Control"] = "no-store"
            response.headers["Referrer-Policy"] = "no-referrer"
            response.headers["X-Content-Type-Options"] = "nosniff"
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; img-src 'self' blob:; media-src blob:; connect-src 'self'; "
                "base-uri 'none'; frame-ancestors 'none'; object-src 'none'; form-action 'none'"
            )
        return response

    @app.get(BASE + "api/identity")
    def identity():
        return receiver.identity()

    @app.api_route(BASE + "api/batch/{key}", methods=["GET", "PUT"])
    @app.post(BASE + "api/batch/{key}/{action}")
    @app.put(BASE + "api/batch/{key}/{asset}/{index}")
    async def batch(request: Request, key: str):
        try:
            params = request.path_params
            args = {"fingerprint": request.headers.get("x-camino-manifest", "")}
            if "asset" in params:
                action = "chunk"
                args.update(
                    asset=params["asset"],
                    index=int(params["index"]),
                    checksum=request.headers.get("x-chunk-sha256", ""),
                    raw=await bounded(request, DEFAULT_CHUNK_BYTES),
                )
            elif "action" in params:
                action = params["action"]
                require(action in ("verify", "close"))
            elif request.method == "PUT":
                action = "begin"
                args.update(raw=await bounded(request, LIMIT))
            else:
                action = "status"
            return await run_in_threadpool(receiver.handle, key, action, **args)
        except Rejected as e:
            return JSONResponse({"error": e.reason}, e.status)
        except MediaStoreError as e:
            return JSONResponse(
                {"error": "incomplete" if e.code == "missing_chunks" else "damaged"}, e.status
            )
        except (StoreConflict, StoreNotFound, ClosedDayError):
            return JSONResponse({"error": "conflict"}, 409)
        except (ValueError, KeyError, TypeError, OverflowError, RecursionError):
            return JSONResponse({"error": "invalid"}, 422)
        except (OSError, sqlite3.Error):
            return JSONResponse({"error": "unavailable"}, 503)

    @app.get(BASE)
    @app.get(BASE + "{name}")
    def shell(name: str = ""):
        if name not in STATIC:
            return Response(status_code=404)
        return FileResponse(
            web / STATIC[name],
            media_type="application/manifest+json" if name.endswith("webmanifest") else None,
        )

    return app


def main():
    import uvicorn

    parser = argparse.ArgumentParser(description="Camino · pouze syntetický archiv na loopbacku")
    parser.add_argument("--resume", help="Jméno již založené laboratorní složky v dočasném adresáři")
    parser.add_argument("--origin", default="http://127.0.0.1:8786")
    parser.add_argument(
        "--share-trip", type=UUID, help="Výslovně povolit jednu zkušební cestu čtenáři při obnově laboratoře"
    )
    args = parser.parse_args()
    require(args.origin == "http://127.0.0.1:8786" or re.fullmatch(REMOTE, args.origin))
    if args.resume:
        require(re.fullmatch(r"camino-record-[a-zA-Z0-9_-]+", args.resume))
        root = Path(tempfile.gettempdir()) / args.resume
        require((root / ".camino-recorder-lab-v1").is_file())
    else:
        require(not args.share_trip)
        root = Path(tempfile.mkdtemp(prefix="camino-record-"))
    print("Samostatný testovací archiv", root.name, flush=True)
    owner = getpass.getpass("Jednorázový kód pro tento běh (alespoň 32 náhodných ASCII znaků) ")
    receiver = Receiver(root)
    app = create_lab(receiver, args.origin, owner)
    if args.share_trip:
        trip = str(args.share_trip)
        require(any(row["id"] == trip for row in receiver.meta.projects()))
        reader = getpass.getpass(
            "Samostatný čtecí kód pro zkušební Viewer (alespoň 32 náhodných ASCII znaků) "
        )
        require(reader != owner and reader.isascii())
        tokens = app.state.viewer.tokens
        if not tokens.authenticate("Bearer " + reader):
            require(not tokens.active_count())
            tokens.add(reader, label="synthetic lab")
        receiver.meta.set_viewer_permission(trip, enabled=True)
    uvicorn.run(app, host="127.0.0.1", port=8786, access_log=False, proxy_headers=False)


if __name__ == "__main__":
    main()
