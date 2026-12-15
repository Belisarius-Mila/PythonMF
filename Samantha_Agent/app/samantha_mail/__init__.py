"""Private, read-only mailbox. Never registered as an agent or relay tool."""
from pathlib import Path

ROOT = Path.home() / "Library/Application Support/SamanthaMail"
SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
MAX_SIZE = 2_000_000


class MailError(Exception):
    """Only these fixed codes may cross the mail boundary."""

    def __init__(self, code, *, retry_after=0):
        self.code = code if code in {
            "account", "scope", "consent", "state", "client", "keychain", "reauth",
            "offline", "busy", "limit", "missing", "private", "invalid", "cancelled",
            "forbidden", "storage", "protocol", "expired", "draft_key", "conflict", "pairing", "terra",
        } else "protocol"
        self.retry_after = retry_after
        super().__init__(self.code)
