"""Private attention queue. Never put message data on the Mac lock screen."""
import subprocess


def notify_owner():
    script = ('display notification "V Poště Samanthy čeká zpráva, která vyžaduje tvoji pozornost." '
              'with title "Samantha"')
    try:
        result = subprocess.run(["/usr/bin/osascript", "-e", script], timeout=5,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return result.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def classify(result, relative):
    handling = result.get("handling")
    owner = handling in {"owner_reply", "owner_codex"}
    important = bool(result.get("important"))
    # Family mail is copied to the owner. Only a personal dependency warrants an interruption.
    return dict(attention=owner or (important and not relative),
                approval=bool(result.get("proposal")), task=handling == "chatgpt" and relative)


def flags(entry, delivery, receipt):
    sent = delivery.get("state", "")
    pending = entry.get("state") == "ready" and not entry.get("closed") and not sent
    task = bool(entry.get("task") and not entry.get("closed") and sent != "accepted")
    return dict(attention=pending and bool(entry.get("attention")),
                approval=pending and bool(entry.get("approval")),
                task=task,
                notification_failed=bool(entry.get("notification_failed") and pending),
                receipt=receipt.get("state", ""), receipt_kind=receipt.get("receipt", ""),
                delivery=sent, manual=bool(entry.get("manual") and pending))
