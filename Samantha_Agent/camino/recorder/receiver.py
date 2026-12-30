"""A single-writer, synthetic receiver with no production path, service or credential defaults."""

from __future__ import annotations

from contextlib import closing, contextmanager
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import sqlite3
import threading
from uuid import UUID, uuid5

from camino.domain.revision_store import RevisionStore
from camino.film.closed_day import ClosedDayStore
from camino.server.media_store import DEFAULT_CHUNK_BYTES, MediaStore
from .manifest import parse, projection, require, uid


class Rejected(Exception):
    def __init__(self, reason="conflict", status=409):
        self.reason, self.status = reason, status
        super().__init__(reason)


def expect(condition, reason="conflict"):
    if not condition:
        raise Rejected(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode()


class LabMetadata(RevisionStore):
    """Keep a pending day out of every Viewer projection, even on an already shared trip."""

    def __init__(self, path, batches):
        self.batches = batches
        super().__init__(path)

    def viewer_snapshot(self, trip_id):
        with closing(sqlite3.connect(self.batches)) as con:
            con.execute("BEGIN")
            pending = set()
            for (raw,) in con.execute("SELECT raw FROM batches WHERE verified=0"):
                manifest = json.loads(raw)["manifest"]
                if manifest["trip"]["id"] == trip_id:
                    pending.add(manifest["day"]["date"])
            snapshot = super().viewer_snapshot(trip_id)
        snapshot["moments"] = [row for row in snapshot["moments"] if row["day"] not in pending]
        return snapshot


class Receiver:
    """One local process or a restart of this exact lab. Never open a native archive as a lab."""

    def __init__(self, directory: Path):
        root = Path(directory)
        require(not root.is_symlink() and root.is_dir() and not root.stat().st_mode & 0o077)
        root = root.resolve()
        require(not root.is_relative_to(Path(__file__).resolve().parents[2]))
        marker = root / ".camino-recorder-lab-v1"
        if not any(root.iterdir()):
            with marker.open("xb") as file:
                file.write(b"synthetic-only\n")
        require(not marker.is_symlink() and marker.is_file() and marker.read_bytes() == b"synthetic-only\n")
        require(all(not p.is_symlink() for p in root.iterdir()))
        self.root = root
        self.lock = threading.RLock()
        self.path = root / "recorder.sqlite"
        if not self.path.exists():
            os.close(os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600))
        require(not self.path.stat().st_mode & 0o077)
        with self.transaction() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS batches(
                id TEXT PRIMARY KEY, raw BLOB NOT NULL, fingerprint TEXT NOT NULL, day TEXT NOT NULL,
                verified INTEGER NOT NULL DEFAULT 0, proof BLOB, closed BLOB)""")
            self.meta = LabMetadata(root / "lab-metadata.sqlite", self.path)
            self.media = MediaStore(
                root / "lab-media.sqlite",
                root / "lab-files",
                asset_lookup=self.meta.asset,
                asset_blocked=self.meta.asset_in_trash,
            )
            self.film = ClosedDayStore(root / "lab-films", self.meta, self.media)
            self.media.recover()

    @contextmanager
    def transaction(self):
        with self.lock, (self.root / ".lab-lock").open("ab") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            with closing(sqlite3.connect(self.path, isolation_level=None)) as con:
                con.row_factory = sqlite3.Row
                con.execute("PRAGMA synchronous=FULL")
                # Each statement is durable before invoking the next independent native store.
                yield con

    def identity(self):
        state = self.meta.state()
        return dict(protocol="camino-lab-1", server=state["server_id"], epoch=state["epoch"])

    def _check(self, data):
        state = self.meta.state()
        expect(not state["exports_blocked"] and not state["reconciliation_required"])
        expect((data["server"], data["epoch"]) == (state["server_id"], state["epoch"]), "different_archive")
        expect(state["writer_device_id"] in (None, data["device"]), "writer_mismatch")
        return state

    def _register(self, con, key, raw):
        data = parse(raw)
        self._check(data)
        m = data["manifest"]
        previous = None
        new_ids = {x["id"] for x in m["items"]} | {m["day"]["id"]}
        for row in con.execute("SELECT * FROM batches ORDER BY rowid"):
            expect(row["verified"] and digest(row["raw"]) == row["fingerprint"])
            registered = parse(row["raw"])
            old = registered["manifest"]
            expect(data["device"] == registered["device"], "writer_mismatch")
            if old["trip"]["id"] == m["trip"]["id"]:
                expect(old["trip"] == m["trip"])
            if old["day"]["id"] == m["day"]["id"]:
                previous = old
            else:
                expect(old["trip"] != m["trip"] or old["day"]["date"] != m["day"]["date"])
                expect(not new_ids.intersection([old["day"]["id"], *(x["id"] for x in old["items"])]))
        if previous:
            expect(previous["trip"] == m["trip"] and previous["day"] == m["day"])
            expect(m["items"][: len(previous["items"])] == previous["items"])
        # Validate all native values before reserving this batch or advancing the writer.
        for _ in projection(m):
            pass
        con.execute(
            "INSERT INTO batches(id,raw,fingerprint,day) VALUES(?,?,?,?)",
            (key, raw, digest(raw), m["day"]["id"]),
        )

    def _project(self, data, operations):
        # Recovery after a crash uses the exact accepted operation, never a new revision.
        for kind, body in operations:
            identifier = body.get("id") or body["clip_id"]
            operation = str(uuid5(UUID(data["device"]), kind + "/" + identifier))
            with self.meta._connection() as con:
                prior = con.execute(
                    "SELECT request_body FROM accepted_operations WHERE id=?", (operation,)
                ).fetchone()
            if prior:
                accepted = json.loads(prior[0])
                expect(
                    accepted["payload"] == body
                    and accepted["kind"] == kind
                    and accepted["device_id"] == data["device"]
                    and accepted["epoch"] == data["epoch"]
                )
                continue
            state = self._check(data)
            envelope = dict(
                contract_version=1,
                epoch=data["epoch"],
                device_id=data["device"],
                operation_id=operation,
                device_sequence=state["cursor"] + 1,
                expected_revision=1 if kind == "append_text" else None,
                kind=kind,
                payload=body,
            )
            self.meta.apply(envelope, encode(envelope))

    def _audit(self, data, operations):
        """Compare the complete native day, including extra rows or changed links, not just totals."""
        state = self._check(data)
        expect(state["writer_device_id"] == data["device"])
        m = data["manifest"]
        with self.meta._connection() as con:
            con.execute("BEGIN")
            actual = {}
            trip = con.execute("SELECT body FROM trips WHERE id=?", (m["trip"]["id"],)).fetchone()
            day = con.execute("SELECT body FROM days WHERE id=?", (m["day"]["id"],)).fetchone()
            expect(trip and day)
            actual["create_trip"] = [json.loads(trip[0])]
            actual["create_day"] = [json.loads(day[0])]
            actual["create_moment"] = [
                x
                for row in con.execute("SELECT body FROM moments ORDER BY rowid")
                if (x := json.loads(row[0]))["day_id"] == m["day"]["id"]
            ]
            roots = {x["id"] for x in actual["create_moment"]}
            for kind, table in (
                ("create_asset", "assets"),
                ("append_text", "text_revisions"),
                ("create_audio_layout", "audio_layouts"),
            ):
                actual[kind] = [
                    json.loads(row[1])
                    for row in con.execute(f"SELECT moment_id,body FROM {table} ORDER BY rowid")
                    if row[0] in roots
                ]
            for kind, rows in actual.items():
                expect(rows == [body for k, body in operations if k == kind], "damaged")
        return state

    def _close(self, con, row, data, operations, state):
        m = data["manifest"]
        expect(not any(x["partial"] for x in m["items"]), "incomplete")
        expect(not con.execute("SELECT 1 FROM batches WHERE verified=0").fetchone(), "incomplete")
        if row["closed"]:
            receipt = json.loads(row["closed"])
            expect(self.film.status(receipt["project_id"])["valid"])
            return receipt
        if row["proof"]:
            proof = json.loads(row["proof"])
        else:

            def subset(kind, keys):
                return [{k: body[k] for k in keys.split()} for name, body in operations if name == kind]

            proof = dict(
                contract_version=1,
                request_id=row["id"],
                trip_id=m["trip"]["id"],
                day_id=m["day"]["id"],
                server_id=data["server"],
                epoch=data["epoch"],
                cursor=state["cursor"],
                device_id=data["device"],
                pending_metadata=0,
                pending_media=0,
                active_uploads=0,
                moments=subset("create_moment", "id revision privacy hidden chapter_date"),
                assets=subset("create_asset", "id moment_id media_kind byte_count sha256"),
            )
            con.execute("UPDATE batches SET proof=? WHERE id=?", (encode(proof), row["id"]))
        receipt = self.film.close(proof)
        con.execute("UPDATE batches SET closed=? WHERE id=?", (encode(receipt), row["id"]))
        return receipt

    def handle(self, key, action, *, raw=b"", fingerprint="", asset="", index=None, checksum=""):
        uid(key)
        with self.transaction() as con:
            row = con.execute("SELECT * FROM batches WHERE id=?", (key,)).fetchone()
            if action == "begin":
                if row:
                    expect(raw == row["raw"])
                else:
                    self._register(con, key, raw)
                    row = con.execute("SELECT * FROM batches WHERE id=?", (key,)).fetchone()
            if not row:
                raise Rejected("absent", 404)
            expect(digest(row["raw"]) == row["fingerprint"], "damaged")
            if action not in ("status", "begin"):
                expect(fingerprint == row["fingerprint"])
            latest = con.execute(
                "SELECT id FROM batches WHERE day=? ORDER BY rowid DESC LIMIT 1", (row["day"],)
            ).fetchone()
            expect(latest[0] == key)
            data = parse(row["raw"])
            self._check(data)
            items = data["manifest"]["items"]
            if action == "chunk":
                expect(not row["verified"] and any(x["kind"] != "text" and x["id"] == asset for x in items))
                expect(digest(raw) == checksum, "damaged")
                self.media.receive_chunk(
                    asset, index, content_length=len(raw), expected_sha256=checksum, stream=io.BytesIO(raw)
                )
                return dict(asset=asset, index=index, sha256=checksum)
            operations = list(projection(data["manifest"]))
            if not row["verified"]:
                self._project(data, operations)
            state = self._audit(data, operations)
            missing = {}
            for kind, body in operations:
                if kind != "create_asset":
                    continue
                identifier = body["id"]
                if row["verified"]:
                    status = self.media.status(identifier)
                else:
                    status, _ = self.media.create_session(identifier)
                if action == "verify" and status["state"] != "verified":
                    expect(not status["missing_chunks"], "incomplete")
                    receipt, _ = self.media.finalize(identifier)
                elif status["state"] == "verified":
                    receipt = status["receipt"]
                else:
                    expect(not row["verified"] and status["state"] == "uploading", "damaged")
                    missing[identifier] = status["missing_chunks"]
                    continue
                expect(
                    receipt["state"] == "verified"
                    and receipt["asset_id"] == identifier
                    and all(
                        receipt[k] == body[k] for k in ("moment_id", "media_kind", "byte_count", "sha256")
                    ),
                    "damaged",
                )
                missing[identifier] = []
            verified = bool(row["verified"])
            if action == "verify" and not verified:
                con.execute("UPDATE batches SET verified=1 WHERE id=?", (key,))
                verified = True
            closed = json.loads(row["closed"]) if row["closed"] else None
            if closed and action != "close":
                expect(self.film.status(closed["project_id"])["valid"])
            if action == "close":
                expect(verified, "incomplete")
                closed = self._close(con, row, data, operations, state)
            return dict(
                id=key,
                fingerprint=row["fingerprint"],
                server=data["server"],
                epoch=data["epoch"],
                count=len(items),
                bytes=sum(x["bytes"] for x in items),
                chunk=DEFAULT_CHUNK_BYTES,
                state="verified" if verified else "waiting",
                missing=missing,
                closed=closed,
            )
