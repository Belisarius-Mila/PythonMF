"""Transactional repository adapter for Cockpit email work decisions."""

from __future__ import annotations

import copy
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

from app.work_repository import (
    JsonWorkRepository,
    OutboxEvent,
    RepositoryMutation,
    RepositoryResult,
    WorkRepositoryError,
)


EMAIL_WORK_DECISION_TOPIC = "email.work_decision.changed"


def read_email_work_decisions(path: Path) -> dict[str, dict[str, Any]]:
    try:
        document = JsonWorkRepository(path, default={"decisions": {}}).read()
    except WorkRepositoryError:
        return {}
    decisions = document.get("decisions", {})
    if not isinstance(decisions, dict):
        return {}
    return {
        str(key): copy.deepcopy(value)
        for key, value in decisions.items()
        if isinstance(value, dict)
    }


def save_email_work_decision(
    *,
    path: Path,
    item_id: str,
    action: str,
    item: Mapping[str, Any] | None = None,
    operation_id: str = "",
    only_if_new: bool = False,
) -> RepositoryResult:
    repository = JsonWorkRepository(path, default={"decisions": {}})
    safe_item = copy.deepcopy(dict(item or {}))

    def update(document: dict[str, Any]) -> RepositoryMutation:
        raw_decisions = document.get("decisions", {})
        if not isinstance(raw_decisions, dict):
            raise WorkRepositoryError("Email decision repository has invalid decisions.")
        decisions = copy.deepcopy(raw_decisions)
        current = decisions.get(item_id)
        if only_if_new and item_id in decisions:
            # A stale scan must never replace a decision already made for this message.
            if not isinstance(current, dict):
                raise WorkRepositoryError("Invalid stored email decision.")
            return RepositoryMutation(
                document=document,
                result={"item_id": item_id, "action": current.get("action", "")},
                changed=False,
            )
        if action:
            if (
                isinstance(current, dict)
                and str(current.get("action", "")) == action
                and current.get("item", {}) == safe_item
            ):
                return RepositoryMutation(
                    document=document,
                    result={"item_id": item_id, "action": action},
                    changed=False,
                )
            decisions[item_id] = {
                "action": action,
                "updated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
                "item": safe_item,
            }
        else:
            if item_id not in decisions:
                return RepositoryMutation(
                    document=document,
                    result={"item_id": item_id, "action": action},
                    changed=False,
                )
            decisions.pop(item_id)
        updated = dict(document)
        updated["decisions"] = decisions
        return RepositoryMutation(
            document=updated,
            result={"item_id": item_id, "action": action},
            outbox=(
                OutboxEvent(
                    topic=EMAIL_WORK_DECISION_TOPIC,
                    aggregate_id=_email_work_aggregate_ref(item_id),
                    payload={"action": action or "clear"},
                ),
            ),
        )

    return repository.transact(update, operation_id=operation_id)


def _email_work_aggregate_ref(item_id: str) -> str:
    digest = hashlib.sha256(f"email-work-decision|{item_id}".encode("utf-8")).hexdigest()[:20]
    return f"emailwork-{digest}"
