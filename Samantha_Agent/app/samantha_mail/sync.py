"""Build the next complete snapshot without modifying the committed one."""
from . import hourly, receipts, MailError
from .drafts import retain_notes
from .message import metadata

DAY = 86400


def retain(data, now):
    rows = data.get("rows", {})
    previous_count = len(rows) + len(data["audit"])
    recent = sorted(rows.items(), key=lambda pair: pair[1]["utc"], reverse=True)
    data["rows"] = {mid: row for mid, row in recent[:100] if now - 30 * DAY < row["utc"] <= now + 300}
    data["audit"] = [e for e in data.get("audit", []) if now - 7 * DAY < e["utc"]][-200:]
    if len(data["rows"]) >= 100:
        data["page"] = ""
    pruned = retain_notes(data.get("notes", {}), data["rows"], now)
    return hourly.retain(data, now) or pruned or len(data["rows"]) + len(data["audit"]) != previous_count


def current(api, mid, *, receipt_mailbox=None):
    try:
        message = api.message(mid)
    except MailError as error:
        if error.code == "missing":
            return None
        raise
    if message["id"] != mid:
        raise MailError("protocol")
    row = metadata(message)
    mailbox = receipt_mailbox or getattr(api, "address", None)
    if row and isinstance(mailbox, str) and mailbox:
        row["verified_direct"] = receipts.direct(message, row, mailbox)
        if receipt_mailbox:
            row["direct"] = row["verified_direct"]
    return row


def changes(api, cursor):
    ids, added, pages = set(), set(), set()
    page = ""
    while True:
        response = api.history(cursor, page)
        for event in response.get("history", []):
            for key in ("messages", "messagesAdded", "messagesDeleted", "labelsAdded", "labelsRemoved"):
                for entry in event.get(key, []):
                    mid = (entry if key == "messages" else entry["message"])["id"]
                    ids.add(mid)
                    if key == "messagesAdded":
                        added.add(mid)
        page = response.get("nextPageToken")
        if not page:
            end = response["historyId"]
            if not isinstance(end, str) or not end:
                raise MailError("protocol")
            return ids, added, end
        if page in pages:
            raise MailError("protocol")
        pages.add(page)


def synchronize(api, old, now, *, more=False, rebuild=False):
    first = not old.get("cursor") or rebuild
    result = dict(old)
    rows = {} if first else dict(old["rows"])
    cursor = api.history_id if first else old["cursor"]
    if first or more:
        page = api.inbox("" if first else old["page"])
        result["page"] = page.get("nextPageToken", "")
        for item in page.get("messages", []):
            mid = item["id"]
            if mid not in rows:
                row = current(api, mid)
                if row:
                    rows[mid] = row
    try:
        ids, added, end = changes(api, cursor)
    except MailError as error:
        if error.code != "missing" or rebuild:
            raise
        api.verify()
        return synchronize(api, old, now, rebuild=True)

    # A passive badge belongs to the row itself. No separate notification is
    # emitted before the snapshot commits, or replayed after a full rebuild.
    for mid in sorted(ids):
        row = current(api, mid)
        if row:
            previous = old["rows"].get(mid, {})
            row["new"] = previous.get("new", False) or (mid in added and not previous)
            rows[mid] = row
        else:
            rows.pop(mid, None)
    if rebuild:
        for mid, row in rows.items():
            if mid in old["rows"]:
                row["new"] = old["rows"][mid].get("new", False)
    result.update(rows=rows, cursor=end)
    retain(result, now)
    return result
