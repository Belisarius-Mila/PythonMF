"""Strict, append-only daily inventory and its projection onto the existing Camino model."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import re
from uuid import UUID, uuid5

from camino.domain.codec import decode_location, exact_object, wire
from camino.domain.model import (
    Asset,
    CaptureTime,
    ContractError,
    JourneyDay,
    Moment,
    MomentKind,
    TextRevision,
    TimeSource,
    Trip,
)
from camino.server.application import _exact_json
from camino.server.media_store import DEFAULT_MAX_ASSET_BYTES

LIMIT = 5 * 1024**2
FORMATS = {
    "photo": ("image/jpeg", "image/png", "image/heic", "image/heif", "image/webp"),
    "video": ("video/mp4", "video/quicktime", "video/webm", "video/x-m4v"),
    "audio": ("audio/mp4", "audio/webm", "audio/ogg", "audio/aac", "audio/x-m4a"),
    "text": ("text/plain",),
}


def require(condition):
    if not condition:
        raise ContractError("invalid recorder manifest")


def uid(value):
    require(type(value) is str and str(UUID(value)) == value)
    return value


def parse(raw: bytes) -> dict:
    data = _exact_json(raw, {"device", "server", "epoch", "manifest"}, max_bytes=LIMIT)
    for field in ("device", "server", "epoch"):
        uid(data[field])
    m = exact_object(data["manifest"], {"version", "trip", "day", "items"})
    require(type(m["version"]) is int and m["version"] == 1)
    t = exact_object(m["trip"], {"id", "name"})
    d = exact_object(m["day"], {"id", "date"})
    require(isinstance(t["name"], str) and 0 < len(t["name"].strip()) <= len(t["name"]) <= 100)
    seen = {uid(t["id"]), uid(d["id"])}
    require(len(seen) == 2 and isinstance(m["items"], list) and 1 <= len(m["items"]) <= 4096)
    roots = set()
    order = 0
    for x in m["items"]:
        exact_object(
            x,
            set(
                "id order parent kind at offset zone location origin mime bytes sha256 duration partial text".split()
            ),
        )
        require(uid(x["id"]) not in seen and type(x["order"]) is int and order < x["order"] < 2**53)
        order = x["order"]
        seen.add(x["id"])
        kind = x["kind"]
        require(kind in FORMATS and x["mime"] in FORMATS[kind])
        if x["parent"] is None:
            roots.add(x["id"])
        else:
            require(kind in ("audio", "text") and x["parent"] in roots)
        require(type(x["partial"]) is bool and (not x["partial"] or kind == "audio"))
        require(x["origin"] in ("camera", "photo_picker", "recording", "typed"))
        require(
            (kind == "text") == (x["origin"] == "typed") and (kind == "audio") == (x["origin"] == "recording")
        )
        require(type(x["at"]) is int and 0 < x["at"] < 2**53 and type(x["offset"]) is int)
        require(x["zone"] is None or (type(x["zone"]) is str and x["zone"].strip() and len(x["zone"]) <= 100))
        capture = capture_time(x)
        require(x["parent"] or capture.initial_chapter_date in (None, d["date"]))
        location = decode_location(x["location"])
        require(location is None or location.usable_at(capture.utc_ms))
        require(type(x["bytes"]) is int and 0 < x["bytes"] <= DEFAULT_MAX_ASSET_BYTES)
        require(isinstance(x["sha256"], str) and re.fullmatch("[0-9a-f]{64}", x["sha256"]))
        require(
            x["duration"] is None
            or (kind in ("audio", "video") and type(x["duration"]) is int and 0 < x["duration"] < 2**53)
        )
        if kind == "text":
            require(type(x["text"]) is str and x["text"].strip() and len(x["text"]) <= 20000)
            text = x["text"].encode()
            require(len(text) == x["bytes"] and sha256(text).hexdigest() == x["sha256"])
        else:
            require(x["text"] is None)
    return data


def capture_time(x):
    utc = datetime.fromtimestamp(x["at"] / 1000, timezone.utc)
    require(-840 <= x["offset"] <= 840)
    if x["origin"] == "photo_picker":
        # The picker may return a converted file. Its mtime is not evidence of capture.
        return CaptureTime(None, None, None, None, TimeSource.IMPORT_ASSIGNMENT, True)
    wall = (utc + timedelta(minutes=x["offset"])).strftime("%Y-%m-%dT%H:%M:%S")
    return CaptureTime(x["at"], wall, x["offset"], x["zone"], TimeSource.DEVICE_CAPTURE)


def projection(m):
    """Preserve each source in the ledger. Viewer reads the last typed revision per Moment."""
    trip = Trip(m["trip"]["id"], m["trip"]["name"], "cs", True, viewer_enabled=False)
    day = JourneyDay(m["day"]["id"], trip.id, m["day"]["date"])
    yield "create_trip", wire(trip)
    yield "create_day", wire(day)
    comments = defaultdict(list)
    previous = {}
    for x in m["items"]:
        key, kind = x["id"], x["kind"]
        root = x["parent"] or key
        if not x["parent"]:
            moment_kind = MomentKind(kind) if kind in {"photo", "video"} else MomentKind.COMMENT
            moment = Moment(
                root,
                trip.id,
                day.id,
                day.local_date,
                moment_kind,
                capture_time(x),
                "diary",
                location=decode_location(x["location"]),
            )
            yield "create_moment", wire(moment)
        if kind == "text":
            comments[root].append(x["text"])
            content = "\n\n".join(comments[root])
            yield (
                "append_text",
                wire(TextRevision(key, root, "typed_source", content, (root,), previous.get(root), x["at"])),
            )
            previous[root] = key
        else:
            yield (
                "create_asset",
                wire(Asset(key, root, kind, x["origin"], x["bytes"], x["sha256"], x["duration"])),
            )
            if kind == "audio":
                clip = str(uuid5(UUID(key), "recorder-clip"))
                yield (
                    "create_audio_layout",
                    {
                        "clip_id": clip,
                        "moment_id": root,
                        "session_id": clip,
                        "previous_clip_id": None,
                        "gap_before_ms": None,
                        "missing_tail": x["partial"],
                        "parts": [{"asset_id": key, "index": 0, "discontinuity_before": False}],
                    },
                )
