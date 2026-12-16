"""Two fixed HTTPS hosts. Only the separate writer has a single-attempt send."""
import http.client
import json
import random
import re
import ssl
import time
from email.utils import parsedate_to_datetime
from urllib.parse import urlencode

import certifi

from . import MailError, MAX_DOCUMENT, MAX_PREVIEW_JSON, SCOPE, SEND_SCOPE
from .local import Keychain, read_private
from .message import HEADER_NAMES
from .oauth import authorize


def request(host, path, *, bearer=None, form=None, limit=1_000_000, envelope=None):
    # Python.org on macOS can have an empty default trust store.
    try:
        context = ssl.create_default_context(cafile=certifi.where())
    except OSError:
        raise MailError("offline") from None
    connection = http.client.HTTPSConnection(host, timeout=12, context=context)
    try:
        if envelope is not None:
            if (host, path) != ("gmail.googleapis.com", "/gmail/v1/users/me/messages/send") or not bearer:
                raise MailError("invalid")
            connection.request("POST", path, json.dumps(envelope).encode(),
                               {"Authorization": "Bearer " + bearer, "Content-Type": "application/json"})
        elif form is not None:
            connection.request("POST", path, urlencode(form),
                               {"Content-Type": "application/x-www-form-urlencoded"})
        else:
            connection.request("GET", path, headers={"Authorization": "Bearer " + bearer})
        response = connection.getresponse()
        raw = response.read(limit + 1)
        if len(raw) > limit:
            raise MailError("limit")
        try:
            data = json.loads(raw)
        except (ValueError, RecursionError):
            data = None
        if not isinstance(data, dict):
            if response.status == 200:
                raise MailError("protocol")
            data = {}
        return response.status, data, response.getheader("Retry-After")
    except (OSError, http.client.HTTPException):
        raise MailError("offline") from None
    finally:
        connection.close()


def retry_seconds(value):
    if not value:
        return 0
    try:
        return max(0, int(value))
    except ValueError:
        try:
            return max(0, parsedate_to_datetime(value).timestamp() - time.time())
        except (TypeError, ValueError, OverflowError):
            return 0


class Gmail:
    scopes = {SCOPE}

    def __init__(self, root, address, stop, *, transport=request, vault=None, consent=authorize):
        self.address, self.stop = address, stop
        self.vault, self.http, self.consent = vault or Keychain(address), transport, consent
        try:
            client = read_private(root / "desktop.json")["installed"]
            self.client = {key: client[key] for key in ("client_id", "client_secret")}
            if (not self.client["client_id"].endswith(".apps.googleusercontent.com")
                    or not self.client["client_secret"]):
                raise MailError("client")
        except (ValueError, TypeError, KeyError, AttributeError):
            raise MailError("client") from None
        self.access = None
        self.expires = 0

    def check(self):
        if self.stop.is_set():
            raise MailError("cancelled")

    def exchange(self, grant):
        self.check()
        code, data, retry = self.http("oauth2.googleapis.com", "/token", form={**self.client, **grant}, limit=32768)
        if code != 200:
            if data.get("error") == "invalid_grant":
                raise MailError("reauth")
            if code >= 500 or code == 429:
                raise MailError("offline", retry_after=retry_seconds(retry))
            raise MailError("consent")
        if set(str(data.get("scope", "")).split()) != self.scopes:
            raise MailError("scope")
        if not data.get("access_token") or str(data.get("token_type", "")).lower() != "bearer":
            raise MailError("consent")
        self.access = data["access_token"]
        self.expires = time.monotonic() + max(0, int(data["expires_in"]) - 60)
        try:
            self.verify()
            self.check()
            if data.get("refresh_token"):
                self.vault.store(data["refresh_token"])
            elif grant["grant_type"] == "authorization_code":
                raise MailError("consent")
        except Exception:
            self.access = None
            raise

    def connect(self):
        self.exchange(self.consent(self.client["client_id"], self.stop.is_set))

    def ready(self):
        self.check()
        if not self.access or self.expires <= time.monotonic():
            self.exchange({"grant_type": "refresh_token", "refresh_token": self.vault.load()})
        else:
            self.verify()

    def verify(self):
        profile = self._get("profile", fields="emailAddress,historyId")
        if profile.get("emailAddress", "").lower() != self.address:
            raise MailError("account")
        self.history_id = profile.get("historyId")
        if not isinstance(self.history_id, str) or not self.history_id:
            raise MailError("protocol")

    def _get(self, resource, *, limit=1_000_000, **fields):
        path = "/gmail/v1/users/me/" + resource + "?" + urlencode(fields, doseq=True)
        for attempt in range(3):
            self.check()
            status, data, retry = self.http("gmail.googleapis.com", path, bearer=self.access, limit=limit)
            self.check()
            if status == 200:
                return data
            if status == 401:
                self.access = None
                raise MailError("reauth")
            if status == 403:
                raise MailError("scope")
            if status == 404:
                raise MailError("missing")
            if status != 429 and not 500 <= status < 600:
                raise MailError("protocol")
            wait = retry_seconds(retry) + random.uniform(0.25, 0.6) * (2 ** attempt)
            if attempt == 2 or wait > 6:
                raise MailError("offline", retry_after=wait)
            if self.stop.wait(wait):
                raise MailError("cancelled")

    def inbox(self, page):
        return self._get("messages", labelIds="INBOX", maxResults=25, fields="messages/id,nextPageToken",
                         **({"pageToken": page} if page else {}))

    def history(self, cursor, page):
        return self._get("history", startHistoryId=cursor, maxResults=100,
                         **({"pageToken": page} if page else {}))

    def message(self, mid, *, full=False):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", mid):
            raise MailError("protocol")
        if full:
            return self._get("messages/" + mid, format="full", fields="id,labelIds,payload", limit=MAX_PREVIEW_JSON)
        return self._get("messages/" + mid, format="metadata", metadataHeaders=HEADER_NAMES,
                         fields="id,threadId,internalDate,labelIds,sizeEstimate,payload/headers", limit=128_000)

    def attachment(self, mid, aid):
        if (not isinstance(mid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", mid)
                or not isinstance(aid, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,2048}", aid)):
            raise MailError("protocol")
        return self._get("messages/" + mid + "/attachments/" + aid,
                         fields="size,data", limit=4 * ((MAX_DOCUMENT + 2) // 3) + 4096)


class SendKeychain(Keychain):
    service = "cz.samantha.mail.gmail.reply.v1"


class Writer(Gmail):
    scopes = {SCOPE, SEND_SCOPE}

    def __init__(self, root, address, stop, **options):
        options.setdefault("vault", SendKeychain(address))
        super().__init__(root, address, stop, **options)

    def connect(self):
        self.exchange(self.consent(self.client["client_id"], self.stop.is_set, scope=SCOPE + " " + SEND_SCOPE))

    def thread(self, tid):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", tid):
            raise MailError("protocol")
        return self._get("threads/" + tid, format="minimal", fields="id,messages/id")

    def send(self, envelope):
        # Never pass this operation through the read retry loop.
        self.accepted_id = None
        self.check()
        code, result, _ = self.http("gmail.googleapis.com", "/gmail/v1/users/me/messages/send",
                                    bearer=self.access, envelope=envelope, limit=32768)
        if (code == 200 and isinstance(result.get("id"), str)
                and re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", result["id"])
                and result.get("threadId") == envelope["threadId"]):
            self.accepted_id = result["id"]
            return "accepted"
        return "failed" if code in {400, 401, 403, 404, 413} else "unknown"

    def sent(self, message_id, *, gmail_id=None):
        if gmail_id is None:
            found = self._get("messages", labelIds="SENT", q="rfc822msgid:" + message_id,
                              maxResults=2, fields="messages/id,nextPageToken")
            rows = found.get("messages", [])
            if len(rows) != 1 or found.get("nextPageToken"):
                return None
            gmail_id = rows[0]["id"]
        if not isinstance(gmail_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", gmail_id):
            return None
        # A document is encoded twice (MIME lines, then Gmail's base64url).
        sent = self._get("messages/" + gmail_id, format="raw", fields="id,threadId,labelIds,raw", limit=2 * MAX_DOCUMENT)
        return sent if sent.get("id") == gmail_id else None
