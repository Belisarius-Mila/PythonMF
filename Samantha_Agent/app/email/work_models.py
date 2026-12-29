"""Shared identity and state model for read-only email work queues."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

from app.documents.vault import safe_text


class EmailWorkState(str, Enum):
    NEW = "new"
    QUEUED = "queued"
    TRASH_REVIEW = "trash_review"


class EmailWorkAction(str, Enum):
    NONE = ""
    PROCESS = "process"
    TRASH_REQUESTED = "trash_requested"


def email_processing_stable_key(provider: str, folder: str, uid: str) -> str:
    provider_key = " ".join(provider.casefold().split())
    folder_key = " ".join((folder or "INBOX").casefold().split())
    uid_key = str(uid).strip()
    if not provider_key or not uid_key:
        return ""
    return "|".join([provider_key, folder_key, uid_key])


def email_processing_legacy_item_id(
    category: str,
    provider: str,
    folder: str,
    uid: str,
    date: str,
    subject: str,
) -> str:
    raw = "|".join([category, provider, folder, uid, date, subject])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def email_processing_item_id(
    category: str,
    provider: str,
    folder: str,
    uid: str,
    date: str,
    subject: str,
) -> str:
    stable_key = email_processing_stable_key(provider, folder, uid)
    if stable_key:
        return hashlib.sha256(stable_key.encode("utf-8")).hexdigest()[:16]
    return email_processing_legacy_item_id(category, provider, folder, uid, date, subject)


def email_processing_item_lookup_keys(item: Mapping[str, Any]) -> set[str]:
    keys = {
        str(item.get("id", "")).strip(),
        str(item.get("legacy_id", "")).strip(),
        str(item.get("source_key", "")).strip(),
        str(item.get("work_ref", "")).strip(),
    }
    stable_key = email_processing_stable_key(
        str(item.get("provider", "")),
        str(item.get("folder", "")),
        str(item.get("uid", "")),
    )
    if stable_key:
        keys.add(stable_key)
    computed_id = email_processing_item_id(
        str(item.get("category", "")),
        str(item.get("provider", "")),
        str(item.get("folder", "")),
        str(item.get("uid", "")),
        str(item.get("date", "")),
        str(item.get("subject", "")),
    )
    if computed_id:
        keys.add(computed_id)
    legacy_id = email_processing_legacy_item_id(
        str(item.get("category", "")),
        str(item.get("provider", "")),
        str(item.get("folder", "")),
        str(item.get("uid", "")),
        str(item.get("date", "")),
        str(item.get("subject", "")),
    )
    if legacy_id:
        keys.add(legacy_id)
    return {key for key in keys if key}


def classify_email_processing_category(subject: str, sender: str = "") -> str:
    value = f"{subject} {sender}".casefold()
    invoice_value = any(
        token in value
        for token in (
            "faktura",
            "invoice",
            "daňový doklad",
            "danovy doklad",
            "objedn",
            "platba",
            "zaplac",
            "booking",
            "temu",
            "apple",
            "doruč",
            "doruc",
            "balík",
            "balicek",
            "zásilk",
            "zasilk",
            "eshop",
            "e-shop",
        )
    )
    if any(
        token in value
        for token in (
            "pojišt",
            "pojist",
            "smlouv",
            "zelen",
            "karta",
            "generali",
            "kooperativa",
            "čpp",
            "cpp",
        )
    ):
        return "pojištění/smlouvy"
    if invoice_value:
        return "faktury/e-shopy"
    if any(token in value for token in ("finanční správa", "financni sprava", "daneelektronicky", "fs.mfcr.cz", "fs.gov.cz")):
        return "úřady/daně"
    if any(token in value for token in ("úřad", "urad", "finanční", "financni", "datov", "správa", "sprava")):
        return "úřady/daně"
    return "ostatní"


@dataclass(frozen=True)
class EmailWorkItem:
    provider: str
    folder: str
    uid: str
    item_id: str
    legacy_id: str
    source_key: str
    state: EmailWorkState
    action: EmailWorkAction

    @classmethod
    def from_mapping(cls, item: Mapping[str, Any]) -> "EmailWorkItem":
        provider = safe_text(str(item.get("provider", "")))[:80]
        folder = safe_text(str(item.get("folder", "") or "INBOX"))[:120]
        uid = safe_text(str(item.get("uid", "")))[:120]
        category = str(item.get("category", ""))
        date = str(item.get("date", ""))
        subject = str(item.get("subject", ""))
        source_key = str(item.get("source_key", "")).strip() or email_processing_stable_key(provider, folder, uid)
        item_id = str(item.get("id", "")).strip() or email_processing_item_id(
            category, provider, folder, uid, date, subject
        )
        legacy_id = str(item.get("legacy_id", "")).strip() or email_processing_legacy_item_id(
            category, provider, folder, uid, date, subject
        )
        raw_action = str(item.get("action", ""))
        try:
            action = EmailWorkAction(raw_action)
        except ValueError:
            action = EmailWorkAction.NONE
        if bool(item.get("is_new_header")):
            state = EmailWorkState.NEW
        elif action is EmailWorkAction.TRASH_REQUESTED:
            state = EmailWorkState.TRASH_REVIEW
        else:
            state = EmailWorkState.QUEUED
        return cls(
            provider=provider,
            folder=folder,
            uid=uid,
            item_id=item_id,
            legacy_id=legacy_id,
            source_key=source_key,
            state=state,
            action=action,
        )

    @property
    def work_ref(self) -> str:
        identity = self.source_key or self.item_id or self.legacy_id
        digest = hashlib.sha256(f"email-work|{identity}".encode("utf-8")).hexdigest()[:16]
        return f"emailworkref-{digest}"

    def enrich_mapping(self, item: Mapping[str, Any]) -> dict[str, Any]:
        enriched = dict(item)
        enriched.update({
            "id": self.item_id,
            "legacy_id": self.legacy_id,
            "source_key": self.source_key,
            "work_ref": self.work_ref,
            "work_state": self.state.value,
            "work_action": self.action.value,
        })
        return enriched


def normalize_email_work_item(item: Mapping[str, Any]) -> dict[str, Any]:
    return EmailWorkItem.from_mapping(item).enrich_mapping(item)
