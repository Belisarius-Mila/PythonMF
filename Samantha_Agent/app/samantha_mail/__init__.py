"""Private mailbox. Never registered as an agent or relay tool."""
from pathlib import Path

ROOT = Path.home() / "Library/Application Support/SamanthaMail"
SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
SEND_SCOPE = "https://www.googleapis.com/auth/gmail.send"
# Gmail's sizeEstimate includes MIME-encoded attachments. Bound the actual
# JSON preview independently from the single authorized document download.
MAX_PREVIEW_JSON = 3_000_000
MAX_DOCUMENT = 20_000_000


class MailError(Exception):
    """Only these fixed codes may cross the mail boundary."""

    def __init__(self, code, *, retry_after=0):
        self.code = code if code in {
            "account", "scope", "consent", "state", "client", "keychain", "reauth",
            "offline", "busy", "limit", "missing", "private", "invalid", "cancelled",
            "forbidden", "storage", "protocol", "expired", "draft_key", "conflict", "pairing", "terra",
            "family", "delivery", "changed", "duplicate", "outbox", "unverified",
        } else "protocol"
        self.retry_after = retry_after
        super().__init__(self.code)
