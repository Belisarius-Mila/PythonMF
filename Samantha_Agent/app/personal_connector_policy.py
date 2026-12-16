"""Local-only WhatsApp grants. A search grant never grants permission to send."""
import json
import re
import secrets

from app.personal_connector import ConnectorError, _photo_mapping

KINDS = {"text", "photo", "video", "document", "multiple"}


def deny(code="FORBIDDEN"):
    raise ConnectorError(code, "Odesílání není pro tohoto příjemce a obsah povolené.")


def view(config):
    policy = config.get("wa_send", {})
    return {"enabled": policy.get("enabled") is True,
            "recipients": {cid: {"mode": item["mode"], "allow": item["allow"]}
                           for cid, item in policy.get("recipients", {}).items()},
            "directories": {key: item["allow"] for key, item in policy.get("directories", {}).items()}}


def _group(grant):
    # Reuse the read-only, exact store + JID + chat + membership binding.
    from app.personal_connector_search import _history
    from app.personal_connector_groups import candidates, verify_group
    with _history() as (db, identity):
        if identity["store"] != grant["store"] or any(
                grant.get(k) != v for k, v in verify_group(db, grant["jid"]).items()):
            deny("CONTACT_CHANGED")
        matches, unnamed = [], []
        for token, jid, title, members in candidates(db, identity["store"]):
            if jid == grant["jid"]:
                matches.append((token, title, members))
            if title is None or title == "":
                unnamed.append(frozenset(row[1] for row in members))
        if len(matches) != 1:
            deny("AMBIGUOUS_CONTACT")
        token, title, members = matches[0]
        if title is None or title == "":
            # A local alias is not a WhatsApp subject. Require the exact store,
            # chat and JID above, plus one distinct, nonempty active roster.
            roster = frozenset(row[1] for row in members)
            if (not roster or len(roster) != len(members) or unnamed.count(roster) != 1
                    or any(not isinstance(j, str) or not re.fullmatch(r"[0-9]{1,24}@(?:lid|s\.whatsapp\.net)", j)
                           for j in roster)):
                deny("AMBIGUOUS_CONTACT")
            return {"title": "", "untitled": True, "members": len(members), "binding": token}
        if not isinstance(title, str) or not title.strip():
            deny("AMBIGUOUS_CONTACT")
        if db.execute("""SELECT count(*) FROM ZWACHATSESSION
                         WHERE ZPARTNERNAME=? AND ZREMOVED=0 AND ZHIDDEN=0""", (title,)).fetchone()[0] != 1:
            deny("AMBIGUOUS_CONTACT")
        return {"title": title, "members": len(members), "binding": token}


def control(whatsapp, data):
    """Only invoked after localhost Host, Origin and peer checks."""
    fields = {"wa_master": {"enabled"}, "wa_permission": {"recipient_id", "mode", "allow"},
              "wa_directory": {"directory", "allow"}}
    action = data.get("action") if isinstance(data, dict) else None
    if (not isinstance(action, str) or action not in fields or data.get("confirmed") is not True
            or set(data) != fields[action] | {"action", "confirmed", "request_id"}):
        deny("CONFIRMATION_REQUIRED")
    from app.personal_connector_whatsapp import check_id, encoded
    rid = check_id(data["request_id"])
    with whatsapp._transaction(enabled=False) as (con, config):
        if whatsapp._operation(con, rid, action, data):
            return view(config)
        policy = config.setdefault("wa_send", {})
        allow = data.get("allow", [])
        if (not isinstance(allow, list) or not all(isinstance(k, str) and k in KINDS for k in allow)
                or len(set(allow)) != len(allow)):
            deny("INVALID_ARGUMENTS")
        nonce = secrets.token_hex(16)
        target = "master"
        if action == "wa_master":
            if type(data["enabled"]) is not bool or (data["enabled"] and not config["enabled"]):
                deny()
            policy.update(enabled=data["enabled"], epoch=nonce, since=whatsapp.clock())
        elif action == "wa_directory":
            target = data["directory"]
            if target == "chatgpt":
                if set(allow) - {"photo", "video", "document"}:
                    deny("INVALID_ARGUMENTS")
                # The native adapter checks draft state at the final send boundary, also for photos.
                con.execute("""UPDATE wa_drafts SET state='cancelled'
                               WHERE state IN ('prepared','manual_handoff','sending')
                               AND EXISTS (SELECT 1 FROM json_each(wa_drafts.body, '$.attachments')
                                           WHERE json_extract(value,'$.directory')='chatgpt')""")
            elif target not in ("documents", "downloads") or set(allow) - {"video", "document"}:
                deny("INVALID_ARGUMENTS")
            folders = policy.setdefault("directories", {})
            if allow:
                mapping = config if target == "chatgpt" else _photo_mapping(config, target)
                if not mapping["enabled"]:
                    deny()
                folders[target] = {"allow": allow, "epoch": nonce, "generation": mapping["generation"]}
            else:
                folders.pop(target, None)
        else:
            target = check_id(data["recipient_id"])
            mode = data["mode"]
            if (mode not in ("manual", "auto", "blocked") or (mode != "auto" and allow)
                    or (mode == "auto" and (not config["enabled"] or not set(allow) - {"multiple"}))):
                deny("INVALID_ARGUMENTS")
            row = con.execute("SELECT revision FROM wa_contacts WHERE active=1 AND id=?", (target,)).fetchone()
            group = config.get("wa_search", {}).get(target, {})
            if not row and group.get("kind") != "group":
                deny("CONTACT_NOT_FOUND")
            entry = {"mode": mode, "allow": sorted(allow), "epoch": nonce, "since": whatsapp.clock(),
                     "revision": row["revision"] if row else group["nonce"]}
            if not row and mode != "blocked":
                entry["group"] = _group(group)
            policy.setdefault("recipients", {})[target] = entry
        con.execute("UPDATE config SET body=? WHERE singleton=1", (encoded(config),))
        whatsapp._record(con, rid, action, data, target)
        return view(config)


def recipient(con, config, cid):
    rule = config.get("wa_send", {}).get("recipients", {}).get(cid, {})
    row = con.execute("SELECT * FROM wa_contacts WHERE id=? AND active=1", (cid,)).fetchone()
    if row:
        result = {"contact_id": cid, "revision": row["revision"], **json.loads(row["body"])}
    else:
        group = config.get("wa_search", {}).get(cid, {})
        if group.get("kind") != "group" or not rule:
            deny("CONTACT_NOT_FOUND")
        if rule["mode"] == "blocked":
            deny()
        current = _group(group)
        if current != rule.get("group"):
            deny("CONTACT_CHANGED")
        result = {"contact_id": cid, "revision": group["nonce"], "alias": group["alias"],
                  "display_name": current["title"] or group["alias"], "kind": "group", "members": current["members"]}
    if rule.get("mode") == "blocked":
        deny()
    if rule and result["revision"] != rule["revision"]:
        deny("CONTACT_CHANGED")
    return result


def required(text, attachments):
    kinds = {item.get("kind", "photo") for item in attachments}
    if text:
        kinds.add("text")
    if len(attachments) > 1:
        kinds.add("multiple")
    return kinds


def authorize(config, body, *, automatic=False, issued=None):
    """Return a version pin, never a reusable bearer token."""
    policy = config.get("wa_send", {})
    who = body["recipient"]
    rule = policy.get("recipients", {}).get(who["contact_id"], {})
    if not config["enabled"] or rule.get("mode") == "blocked":
        deny()
    if rule and rule["revision"] != who["revision"]:
        deny("CONTACT_CHANGED")
    if not automatic:
        return None
    if (policy.get("enabled") is not True or rule.get("mode") != "auto"
            or not required(body["text"], body["attachments"]) <= set(rule["allow"])):
        return None
    if issued is not None and issued < max(policy["since"], rule["since"]):
        return None
    return {"epoch": policy["epoch"], "permission": rule["epoch"]}
