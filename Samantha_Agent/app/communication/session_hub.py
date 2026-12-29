"""Single owner of Samantha's canonical Codex thread and turn lifecycle."""

from __future__ import annotations

import copy
import json
import re
import threading
from contextlib import nullcontext
from pathlib import Path
from typing import Any, Callable

from app.codex_appserver import AppServerError, AppServerTurnInterrupted, CodexAppServerClient, TurnReceipt, utc_now
from app.file_persistence import atomic_write_json


CLIENT_MESSAGE_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
MAX_MESSAGES = 500
MAX_PREVIOUS_THREADS = 20


class SessionHubError(RuntimeError):
    """Base error for the canonical communication session."""


class SessionBusyError(SessionHubError):
    """Raised when another client already owns the active turn."""


class SessionDeliveryUnknownError(SessionHubError):
    """Raised when retrying could duplicate an ambiguously accepted turn."""


def empty_session_state() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "thread_id": "",
        "thread_created_at": "",
        "updated_at": "",
        "connection_state": "disconnected",
        "connection_generation": 0,
        "active_turn": None,
        "messages": [],
        "previous_threads": [],
    }


class CanonicalSessionHub:
    """Persist one canonical thread and serialize all Cockpit turns fail-closed."""

    def __init__(
        self,
        *,
        state_path: Path,
        workspace: Path,
        client_factory: Callable[[], CodexAppServerClient],
        developer_instructions: str,
        sandbox: str,
        sandbox_policy: dict[str, Any],
        approval_policy: str,
        reasoning_effort: str,
        model: str | None = None,
        config_overrides: dict[str, Any] | None = None,
        delivery_recovery_reader: Callable[[str, str], TurnReceipt | None] | None = None,
        ephemeral_thread: bool = False,
    ):
        self.state_path = Path(state_path)
        self.workspace = Path(workspace).resolve()
        self.client_factory = client_factory
        self.developer_instructions = str(developer_instructions).strip()
        self.sandbox = str(sandbox).strip()
        self.sandbox_policy = copy.deepcopy(sandbox_policy)
        self.approval_policy = str(approval_policy).strip()
        self.reasoning_effort = str(reasoning_effort).strip()
        self.model = str(model).strip() if model else None
        self.config_overrides = copy.deepcopy(config_overrides)
        self.delivery_recovery_reader = delivery_recovery_reader
        self.ephemeral_thread = ephemeral_thread
        self._state_lock = threading.RLock()
        self._turn_lock = threading.Lock()
        self._client: CodexAppServerClient | None = None
        self._state = empty_session_state() if ephemeral_thread else self._load_state()

    def _load_state(self) -> dict[str, Any]:
        if not self.state_path.exists():
            return empty_session_state()
        try:
            loaded = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise SessionHubError("Stav kanonické relace nelze bezpečně načíst.") from exc
        if not isinstance(loaded, dict) or loaded.get("schema_version") != 1:
            raise SessionHubError("Stav kanonické relace má neznámé schéma.")

        state = empty_session_state()
        state["thread_id"] = str(loaded.get("thread_id") or "").strip()
        state["thread_created_at"] = str(loaded.get("thread_created_at") or "").strip()
        state["updated_at"] = str(loaded.get("updated_at") or "").strip()
        state["connection_generation"] = max(0, int(loaded.get("connection_generation") or 0))
        messages = loaded.get("messages")
        if isinstance(messages, list):
            state["messages"] = [copy.deepcopy(item) for item in messages if isinstance(item, dict)][-MAX_MESSAGES:]
        previous_threads = loaded.get("previous_threads")
        if isinstance(previous_threads, list):
            state["previous_threads"] = [
                copy.deepcopy(item) for item in previous_threads if isinstance(item, dict)
            ][-MAX_PREVIOUS_THREADS:]
        for item in state["messages"]:
            if item.get("status") == "pending":
                item["status"] = "delivery_unknown"
                item["recovery_required"] = True
        state["connection_state"] = "disconnected"
        state["active_turn"] = None
        return state

    def _save_locked(self) -> None:
        self._state["updated_at"] = utc_now()
        if not self.ephemeral_thread:
            atomic_write_json(self.state_path, self._state, ensure_ascii=False, indent=2)

    def snapshot(self) -> dict[str, Any]:
        with self._state_lock:
            payload = copy.deepcopy(self._state)
            payload["connected"] = bool(self._client and self._client.running)
            payload["turn_busy"] = self._turn_lock.locked()
            payload["thread_message_count"] = self._thread_message_count_locked(
                str(self._state.get("thread_id") or "")
            )
            payload["rotation_count"] = len(self._state["previous_threads"])
            return payload

    def protocol_diagnostics(self) -> dict[str, Any]:
        """Read volatile connection facts separately from the persisted session."""
        with self._state_lock:
            client = self._client
            generation = int(self._state.get("connection_generation", 0))
            if client is None:
                return {"available": False, "connection_generation": generation, "status": "not_attached"}
            reader = getattr(client, "protocol_diagnostics", None)
            if not callable(reader):
                return {"available": False, "connection_generation": generation, "status": "unsupported_adapter"}
            details = reader()
            if not isinstance(details, dict):
                return {"available": False, "connection_generation": generation, "status": "unverified"}
            return {"available": True, "connection_generation": generation, "details": copy.deepcopy(details)}

    def _thread_message_count_locked(self, thread_id: str) -> int:
        target = str(thread_id or "").strip()
        if not target:
            return 0
        return sum(1 for item in self._state["messages"] if item.get("thread_id") == target)

    def _has_unresolved_delivery_locked(self) -> bool:
        """A later completed turn is the recovery boundary for older uncertainty."""
        for item in reversed(self._state["messages"]):
            status = str(item.get("status") or "")
            if status == "completed":
                return False
            if status in {"pending", "delivery_unknown"} or item.get("recovery_required") is True:
                return True
        return False

    def _thread_config(self) -> dict[str, Any]:
        # Copy for every lifecycle operation: clients must not mutate the policy
        # used for the next reconnect or explicit rotation.
        return ({"config_overrides": copy.deepcopy(self.config_overrides)}
                if self.config_overrides is not None else {})

    def _new_client_locked(self) -> CodexAppServerClient:
        client: CodexAppServerClient | None = None
        try:
            client = self.client_factory()
            thread_id = str(self._state.get("thread_id") or "")
            if thread_id:
                try:
                    client.resume_thread(
                        thread_id,
                        cwd=self.workspace,
                        developer_instructions=self.developer_instructions,
                        sandbox=self.sandbox,
                        approval_policy=self.approval_policy,
                        model=self.model,
                        **self._thread_config(),
                    )
                except AppServerError:
                    if self._thread_message_count_locked(thread_id):
                        raise
                    # Codex doesn't materialize a new persistent thread until its
                    # first turn. Replacing an empty, non-resumable ID loses no work.
                    thread_id = ""
            if not thread_id:
                thread_id = client.start_thread(
                    cwd=self.workspace,
                    ephemeral=self.ephemeral_thread,
                    developer_instructions=self.developer_instructions,
                    sandbox=self.sandbox,
                    approval_policy=self.approval_policy,
                    model=self.model,
                    **self._thread_config(),
                )
                self._state["thread_id"] = thread_id
                self._state["thread_created_at"] = utc_now()
            self._client = client
            self._state["connection_state"] = "connected"
            self._state["connection_generation"] = int(self._state["connection_generation"]) + 1
            self._save_locked()
            return client
        except Exception:
            if client is not None:
                client.close()
            self._state["connection_state"] = "error"
            self._save_locked()
            raise

    def connect(self) -> dict[str, Any]:
        with self._state_lock:
            if self._client is None or not self._client.running:
                self._close_client_locked()
                self._new_client_locked()
            return self.snapshot()

    def _close_client_locked(self) -> None:
        client = self._client
        self._client = None
        if client is not None:
            client.close()

    def close(self) -> None:
        if self._turn_lock.locked():
            raise SessionBusyError("Kanonickou relaci nelze zavřít během aktivního tahu.")
        with self._state_lock:
            self._close_client_locked()
            self._state["connection_state"] = "disconnected"
            self._state["active_turn"] = None
            self._save_locked()

    def rotation_status(self) -> dict[str, Any]:
        with self._state_lock:
            thread_id = str(self._state.get("thread_id") or "")
            blockers: list[str] = []
            if not thread_id:
                blockers.append("Aktivní profil zatím nemá vlákno k rotaci.")
            if self._turn_lock.locked() or self._state.get("active_turn"):
                blockers.append("Vlákno nelze rotovat během aktivního tahu.")
            if self._has_unresolved_delivery_locked():
                blockers.append("Vlákno nelze rotovat při nejistém doručení.")
            return {
                "ok": True,
                "ready": not blockers,
                "thread_id": thread_id,
                "thread_message_count": self._thread_message_count_locked(thread_id),
                "rotation_count": len(self._state["previous_threads"]),
                "blockers": blockers,
            }

    def rotate_thread(self, *, expected_thread_id: str) -> dict[str, Any]:
        expected = str(expected_thread_id or "").strip()
        if not expected:
            raise SessionHubError("Chybí očekávané ID rotovaného vlákna.")
        if not self._turn_lock.acquire(blocking=False):
            raise SessionBusyError("Vlákno nelze rotovat během aktivního tahu.")

        new_client: CodexAppServerClient | None = None
        try:
            with self._state_lock:
                current_thread_id = str(self._state.get("thread_id") or "")
                if not current_thread_id:
                    raise SessionHubError("Aktivní profil zatím nemá vlákno k rotaci.")
                if current_thread_id != expected:
                    raise SessionHubError("Aktivní vlákno se mezitím změnilo; rotaci zopakuj.")
                if self._state.get("active_turn"):
                    raise SessionBusyError("Vlákno nelze rotovat během aktivního tahu.")
                if self._has_unresolved_delivery_locked():
                    raise SessionDeliveryUnknownError(
                        "Vlákno nelze rotovat, dokud není vyřešené nejisté doručení."
                    )

                new_client = self.client_factory()
                new_thread_id = new_client.start_thread(
                    cwd=self.workspace,
                    ephemeral=self.ephemeral_thread,
                    developer_instructions=self.developer_instructions,
                    sandbox=self.sandbox,
                    approval_policy=self.approval_policy,
                    model=self.model,
                    **self._thread_config(),
                )
                if new_thread_id == current_thread_id:
                    raise SessionHubError("App-server při rotaci nevrátil nové vlákno.")

                old_client = self._client
                old_state = copy.deepcopy(self._state)
                rotated_at = utc_now()
                self._state["previous_threads"].append(
                    {
                        "thread_id": current_thread_id,
                        "thread_created_at": str(self._state.get("thread_created_at") or ""),
                        "rotated_at": rotated_at,
                        "message_count": self._thread_message_count_locked(current_thread_id),
                    }
                )
                self._state["previous_threads"] = self._state["previous_threads"][-MAX_PREVIOUS_THREADS:]
                self._state["thread_id"] = new_thread_id
                self._state["thread_created_at"] = rotated_at
                self._state["connection_state"] = "connected"
                self._state["connection_generation"] = int(self._state["connection_generation"]) + 1
                self._state["active_turn"] = None
                self._client = new_client
                try:
                    self._save_locked()
                except Exception:
                    self._state = old_state
                    self._client = old_client
                    raise
                new_client = None
                if old_client is not None:
                    try:
                        old_client.close()
                    except Exception:
                        # Rotation is already atomically persisted. A stale client
                        # connection must not turn that success into ambiguity.
                        pass
                return {
                    "ok": True,
                    "rotated": True,
                    "previous_thread_id": current_thread_id,
                    "thread_id": new_thread_id,
                    "rotation_count": len(self._state["previous_threads"]),
                }
        finally:
            if new_client is not None:
                new_client.close()
            self._turn_lock.release()

    def _message_locked(self, client_message_id: str) -> dict[str, Any] | None:
        for item in self._state["messages"]:
            if item.get("client_message_id") == client_message_id:
                return item
        return None

    def _recovery_receipt_after_failure(
        self,
        *,
        thread_id: str,
        client_message_id: str,
    ) -> TurnReceipt | None:
        reader = self.delivery_recovery_reader
        if reader is None:
            return None
        try:
            receipt = reader(thread_id, client_message_id)
        except Exception:
            return None
        if (
            not isinstance(receipt, TurnReceipt)
            or receipt.thread_id != thread_id
            or receipt.client_message_id != client_message_id
            or not receipt.delivered
        ):
            return None
        return receipt

    def replace_completed_answer(self, *, client_message_id: str, answer: str) -> dict[str, Any]:
        """Persist a post-processed answer without changing turn delivery facts."""

        clean_id = str(client_message_id or "").strip()
        clean_answer = str(answer or "").strip()
        if not CLIENT_MESSAGE_ID_RE.fullmatch(clean_id):
            raise SessionHubError("Dokončená odpověď nemá platné client_message_id.")
        if not clean_answer:
            raise SessionHubError("Dokončenou odpověď nelze nahradit prázdným textem.")
        if self._turn_lock.locked():
            raise SessionBusyError("Odpověď nelze upravit během aktivního tahu.")
        with self._state_lock:
            entry = self._message_locked(clean_id)
            if entry is None or entry.get("status") != "completed":
                raise SessionHubError("K nahrazení není dostupná dokončená odpověď.")
            entry["answer"] = clean_answer
            self._save_locked()
            return copy.deepcopy(entry)

    def reconcile_completed_delivery(
        self,
        *,
        client_message_id: str,
        thread_id: str,
        turn_id: str,
        completed_at: str,
        answer: str,
    ) -> dict[str, Any]:
        """Persist externally proven completion without sending the turn again."""

        clean_client_id = str(client_message_id or "").strip()
        clean_thread_id = str(thread_id or "").strip()
        clean_turn_id = str(turn_id or "").strip()
        clean_completed_at = str(completed_at or "").strip()
        clean_answer = str(answer or "").strip()
        if not CLIENT_MESSAGE_ID_RE.fullmatch(clean_client_id):
            raise SessionHubError("Obnova dokončení nemá platné client_message_id.")
        if not CLIENT_MESSAGE_ID_RE.fullmatch(clean_thread_id):
            raise SessionHubError("Obnova dokončení nemá platné ID vlákna.")
        if not CLIENT_MESSAGE_ID_RE.fullmatch(clean_turn_id):
            raise SessionHubError("Obnova dokončení nemá platné ID tahu.")
        if not clean_completed_at or not clean_answer:
            raise SessionHubError("Obnova dokončení nemá úplný doklad.")
        if not self._turn_lock.acquire(blocking=False):
            raise SessionBusyError("Dokončení nelze obnovit během aktivního tahu.")
        try:
            with self._state_lock:
                if self._state.get("active_turn"):
                    raise SessionBusyError("Dokončení nelze obnovit během aktivního tahu.")
                if str(self._state.get("thread_id") or "") != clean_thread_id:
                    raise SessionHubError("Aktivní vlákno se od nalezeného důkazu liší.")
                entry = self._message_locked(clean_client_id)
                if entry is None:
                    raise SessionHubError("K obnově není dostupný záznam zprávy.")
                if entry is not self._state["messages"][-1]:
                    raise SessionHubError("Obnovit lze jen poslední nejisté doručení.")
                if (
                    entry.get("status") != "delivery_unknown"
                    or entry.get("recovery_required") is not True
                    or str(entry.get("thread_id") or "") != clean_thread_id
                ):
                    raise SessionHubError("Záznam už není v očekávaném stavu nejistého doručení.")
                entry.update(
                    {
                        "completed_at": clean_completed_at,
                        "status": "completed",
                        "answer": clean_answer,
                        "turn_id": clean_turn_id,
                        "delivery_confirmed": True,
                        "recovery_required": False,
                    }
                )
                self._state["active_turn"] = None
                if not self._client or not self._client.running:
                    self._state["connection_state"] = "disconnected"
                self._save_locked()
                return copy.deepcopy(entry)
        finally:
            self._turn_lock.release()

    def send(
        self,
        *,
        text: str,
        client_message_id: str,
        client_sent_at: str = "",
        model_input_text: str | None = None,
        output_schema: dict[str, Any] | None = None,
        read_only: bool = False,
        work_observer: Any = None,
    ) -> dict[str, Any]:
        clean_text = str(text or "").strip()
        clean_model_input = str(model_input_text if model_input_text is not None else clean_text).strip()
        clean_id = str(client_message_id or "").strip()
        if not clean_text:
            raise SessionHubError("Nelze odeslat prázdnou zprávu.")
        if not clean_model_input:
            raise SessionHubError("Modelový vstup kanonické relace je prázdný.")
        if not CLIENT_MESSAGE_ID_RE.fullmatch(clean_id):
            raise SessionHubError("Zpráva nemá platný client_message_id.")

        with self._state_lock:
            existing = self._message_locked(clean_id)
            if existing is not None:
                if existing.get("status") == "completed" or (existing.get("status") == "interrupted" and existing.get("terminal_confirmed") is True):
                    return {"ok": True, "duplicate_prevented": True, "entry": copy.deepcopy(existing)}
                raise SessionDeliveryUnknownError(
                    "Tato zpráva už byla přijata bez konečného důkazu; automaticky ji neposílám znovu."
                )

        if not self._turn_lock.acquire(blocking=False):
            raise SessionBusyError("Kanonická relace právě dokončuje jiný tah.")
        try:
            with self._state_lock:
                existing = self._message_locked(clean_id)
                if existing is not None:
                    if existing.get("status") == "completed" or (existing.get("status") == "interrupted" and existing.get("terminal_confirmed") is True):
                        return {"ok": True, "duplicate_prevented": True, "entry": copy.deepcopy(existing)}
                    raise SessionDeliveryUnknownError(
                        "Tato zpráva už byla přijata bez konečného důkazu; automaticky ji neposílám znovu."
                    )
                client = self._client if self._client and self._client.running else self._new_client_locked()
                if work_observer is not None:
                    work_observer.assert_thread(str(self._state["thread_id"]))
                pending = {
                    "client_message_id": clean_id,
                    "client_sent_at": str(client_sent_at or "").strip(),
                    "received_at": utc_now(),
                    "completed_at": "",
                    "status": "pending",
                    "user_text": clean_text,
                    "answer": "",
                    "thread_id": str(self._state["thread_id"]),
                    "turn_id": "",
                    "delivery_confirmed": False,
                    "recovery_required": False,
                }
                self._state["messages"].append(pending)
                self._state["messages"] = self._state["messages"][-MAX_MESSAGES:]
                self._state["active_turn"] = {
                    "client_message_id": clean_id,
                    "started_at": pending["received_at"],
                }
                self._save_locked()

            recovered_after_transport_failure = False
            try:
                with self._state_lock:
                    bound_thread = str(self._state["thread_id"])
                    bound_generation = self._state.get("connection_generation", 0)
                    bound_policy = copy.deepcopy((self.model, self.reasoning_effort, self.sandbox_policy, self.approval_policy))
                def original_steer_guard():
                    with self._state_lock:
                        active = self._state.get("active_turn") or {}
                        return bool(self._client is client and client.running
                                    and self._state.get("thread_id") == bound_thread
                                    and self._state.get("connection_generation", 0) == bound_generation
                                    and active.get("client_message_id") == clean_id
                                    and (self.model, self.reasoning_effort, self.sandbox_policy, self.approval_policy) == bound_policy)
                observing = work_observer.attach(client, bound_thread, guard=original_steer_guard) if work_observer else nullcontext(None)
                with observing as accepted:
                    options = {"on_turn_accepted": accepted, "allow_steer": True, "allow_interrupt": True,
                               "on_usage": work_observer.measured} if accepted else {}
                    if output_schema is not None:
                        options["output_schema"] = output_schema
                    receipt: TurnReceipt = client.send_text(
                        thread_id=str(self._state["thread_id"]),
                        text=clean_model_input,
                        client_message_id=clean_id,
                        effort=self.reasoning_effort,
                        sandbox_policy=({"type": "readOnly", "networkAccess": False}
                                        if read_only else self.sandbox_policy),
                        approval_policy=self.approval_policy,
                        model=self.model,
                        **options,
                    )
            except AppServerTurnInterrupted as exc:
                if (work_observer is None or exc.thread_id != bound_thread or exc.client_message_id != clean_id
                        or not exc.turn_id):
                    raise SessionHubError("Zastavení neodpovídá původní práci.") from exc
                with self._state_lock:
                    entry = self._message_locked(clean_id)
                    if entry is None or entry["thread_id"] != exc.thread_id:
                        raise SessionHubError("Chybí původní záznam zastavené práce.") from exc
                    entry.update(status="interrupted", terminal_confirmed=True, recovery_required=False,
                                 delivery_confirmed=False, turn_id=exc.turn_id, completed_at=utc_now(), answer=exc.answer)
                    self._state["active_turn"] = None
                    self._state["connection_state"] = "connected"
                    self._save_locked()
                    return {"ok": True, "duplicate_prevented": False, "entry": copy.deepcopy(entry)}
            except Exception as exc:
                recovered_receipt = self._recovery_receipt_after_failure(
                    thread_id=str(self._state["thread_id"]),
                    client_message_id=clean_id,
                )
                if recovered_receipt is not None:
                    receipt = recovered_receipt
                    recovered_after_transport_failure = True
                    with self._state_lock:
                        self._close_client_locked()
                else:
                    with self._state_lock:
                        entry = self._message_locked(clean_id)
                        if entry is not None:
                            entry["status"] = "delivery_unknown"
                            entry["recovery_required"] = True
                        self._state["active_turn"] = None
                        self._state["connection_state"] = "error"
                        self._close_client_locked()
                        self._save_locked()
                    if isinstance(exc, AppServerError):
                        raise
                    raise SessionHubError("Tah kanonické relace selhal bez jistoty doručení.") from exc

            with self._state_lock:
                entry = self._message_locked(clean_id)
                if entry is None:
                    raise SessionHubError("Po dokončení tahu chybí jeho persistovaný záznam.")
                entry.update(
                    {
                        "completed_at": receipt.completed_at,
                        "status": "completed",
                        "answer": receipt.answer,
                        "thread_id": receipt.thread_id,
                        "turn_id": receipt.turn_id,
                        "delivery_confirmed": receipt.delivered,
                        "token_measurement": getattr(receipt, "token_measurement", None),
                        "recovery_required": False,
                    }
                )
                self._state["active_turn"] = None
                self._state["connection_state"] = (
                    "disconnected" if recovered_after_transport_failure else "connected"
                )
                self._save_locked()
                return {
                    "ok": True,
                    "duplicate_prevented": False,
                    "recovered_after_transport_failure": recovered_after_transport_failure,
                    "entry": copy.deepcopy(entry),
                    "_generated_images": [
                        dict(image) for image in receipt.generated_images
                    ],
                }
        finally:
            self._turn_lock.release()
