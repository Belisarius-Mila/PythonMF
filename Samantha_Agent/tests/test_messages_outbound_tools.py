from __future__ import annotations

import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from app.messages.outbound import (
    MACOS_MESSAGES_EPOCH,
    MessageDeliveryStatus,
    read_latest_outbound_message_status,
    resolve_message_recipient,
    send_via_messages_app,
    send_confirmed_sms_rcs_text,
)


class MessagesOutboundToolsTests(unittest.TestCase):
    def test_requires_explicit_confirmation_before_sender_is_called(self) -> None:
        called = False

        def sender(phone: str, text: str, service: str) -> None:
            nonlocal called
            called = True

        with tempfile.TemporaryDirectory() as temp_dir:
            result = send_confirmed_sms_rcs_text(
                contact_name="Karolina",
                message_text="Test",
                user_confirmed=False,
                confirmation_text="",
                contacts_path=_contacts_path(Path(temp_dir)),
                sender=sender,
            )

        self.assertFalse(called)
        self.assertIn("chybi samostatne potvrzeni", result)

    def test_confirmed_send_reports_delivered_status(self) -> None:
        calls: list[tuple[str, str, str]] = []

        def sender(phone: str, text: str, service: str) -> None:
            calls.append((phone, text, service))

        def verifier(
            phone: str,
            sent_after_ns: int,
            db_path: Path,
            attempts: int,
            interval: float,
        ) -> MessageDeliveryStatus:
            return MessageDeliveryStatus(
                status="delivered",
                service="RCS",
                is_sent=1,
                is_delivered=1,
                error=0,
                date="2026-05-28T14:35:00+02:00",
                handle=phone,
            )

        with tempfile.TemporaryDirectory() as temp_dir:
            result = send_confirmed_sms_rcs_text(
                contact_name="Karolina",
                message_text="Test zprava",
                user_confirmed=True,
                confirmation_text="Potvrzuji, odeslat SMS/RCS kontaktu Karolina: Test zprava",
                contacts_path=_contacts_path(Path(temp_dir)),
                sender=sender,
                verifier=verifier,
            )

        self.assertEqual(calls, [("+420777111222", "Test zprava", "SMS")])
        self.assertIn("delivered", result)
        self.assertIn("is_sent: 1", result)
        self.assertIn("is_delivered: 1", result)
        self.assertIn("error: 0", result)
        self.assertNotIn("+420777111222", result)

    def test_resolves_contact_alias_from_private_contacts_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            recipient = resolve_message_recipient(
                contact_name="karolína",
                contacts_path=_contacts_path(Path(temp_dir)),
            )

        self.assertEqual(recipient.display_name, "Karolina Cossement")
        self.assertEqual(recipient.phone, "+420777111222")

    def test_reads_failed_status_from_messages_database(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "chat.db"
            sent_after_ns = _create_messages_db_with_row(db_path, error=4)

            result = read_latest_outbound_message_status(
                phone="+420777111222",
                sent_after_ns=sent_after_ns,
                db_path=db_path,
            )

        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.status, "failed")
        self.assertEqual(result.error, 4)
        self.assertEqual(result.is_sent, 0)
        self.assertEqual(result.is_delivered, 0)

    def test_messages_app_is_activated_before_applescript_send(self) -> None:
        with patch("app.messages.outbound.subprocess.run") as run:
            send_via_messages_app("+420777111222", "Test zprava", "SMS")

        self.assertEqual(len(run.call_args_list), 2)
        self.assertEqual(
            run.call_args_list[0].args[0],
            ["osascript", "-e", 'tell application "Messages" to activate'],
        )
        self.assertEqual(run.call_args_list[1].args[0][0:2], ["osascript", "-e"])
        self.assertEqual(run.call_args_list[1].args[0][-3:], ["+420777111222", "Test zprava", "SMS"])


def _contacts_path(root: Path) -> Path:
    path = root / "family_contacts.json"
    path.write_text(
        json.dumps(
            {
                "contacts": [
                    {
                        "name": "Karolina Cossement",
                        "aliases": ["Karolina", "Karolína"],
                        "phone": "+420777111222",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    return path


def _create_messages_db_with_row(db_path: Path, error: int = 0) -> int:
    sent_at = int(
        (datetime(2026, 5, 28, 12, 35, tzinfo=timezone.utc) - MACOS_MESSAGES_EPOCH)
        .total_seconds()
        * 1_000_000_000
    )
    before = sent_at - 1_000_000_000
    with sqlite3.connect(db_path) as conn:
        conn.execute("CREATE TABLE handle (ROWID INTEGER PRIMARY KEY, id TEXT)")
        conn.execute(
            """
            CREATE TABLE message (
                date INTEGER,
                handle_id INTEGER,
                service TEXT,
                is_from_me INTEGER,
                is_sent INTEGER,
                is_delivered INTEGER,
                error INTEGER
            )
            """
        )
        conn.execute("INSERT INTO handle (ROWID, id) VALUES (1, '+420777111222')")
        conn.execute(
            """
            INSERT INTO message (
                date, handle_id, service, is_from_me, is_sent, is_delivered, error
            ) VALUES (?, 1, 'SMS', 1, 0, 0, ?)
            """,
            (sent_at, error),
        )
    return before


class CalendarSMSCorrelationTests(unittest.TestCase):
    def setUp(self):
        from app.family_calendar_sms_transport import MessagesSMS
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/'chat.db';self.phone='+420700000001';self.text='Synthetic exact SMS'
        with sqlite3.connect(self.path) as db:
            db.execute('CREATE TABLE handle(id TEXT)')
            db.execute('INSERT INTO handle VALUES(?)',(self.phone,))
            db.execute('INSERT INTO handle VALUES(?)',('+421700000001',))
            db.execute('CREATE TABLE message(text TEXT,handle_id INTEGER,service TEXT,is_from_me INTEGER,is_sent INTEGER,is_delivered INTEGER,error INTEGER)')
        self.add(self.text)
        self.transport=MessagesSMS(self.path,sender=lambda *args:self.add(self.text),attempts=1,pause=lambda _:None)

    def add(self,text,handle=1,service='SMS',sent=1,delivered=0,error=0):
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT INTO message VALUES(?,?,?,?,?,?,?)',(text,handle,service,1,sent,delivered,error))

    def test_requires_new_row_exact_body_and_full_recipient(self):
        anchor=self.transport.preflight();self.assertEqual(anchor,1)
        result=self.transport.send(self.phone,self.text,anchor)
        self.assertEqual(result.state,'sent');self.assertGreater(result.row_id,anchor)
        for sender in (lambda *a:None,lambda *a:self.add('unrelated message'),lambda *a:self.add(self.text,handle=2)):
            self.transport.sender=sender;anchor=self.transport.preflight()
            self.assertEqual(self.transport.send(self.phone,self.text,anchor).state,'unknown')

    def test_verified_delivery_failure_and_unexpected_imessage_stay_distinct(self):
        for kwargs,state in [({'delivered':1},'delivered'),({'sent':0,'error':1},'failed'),({'service':'iMessage'},'unknown'),({'sent':0},'unknown')]:
            self.transport.sender=lambda *a:self.add(self.text,**kwargs)
            result=self.transport.send(self.phone,self.text,self.transport.preflight());self.assertEqual(result.state,state)

    def test_multiple_new_matches_and_unreadable_attributed_only_body_are_unknown(self):
        self.transport.sender=lambda *a:(self.add(self.text),self.add(self.text))
        self.assertEqual(self.transport.send(self.phone,self.text,self.transport.preflight()).state,'unknown')
        self.transport.sender=lambda *a:self.add(None)
        self.assertEqual(self.transport.send(self.phone,self.text,self.transport.preflight()).state,'unknown')

    def test_original_rcs_receipt_uses_decoded_exact_text_without_sending(self):
        from unittest.mock import Mock
        with sqlite3.connect(self.path) as db:
            db.execute('ALTER TABLE message ADD COLUMN attributedBody BLOB')
            db.execute('INSERT INTO message VALUES(NULL,1,\'RCS\',1,1,1,0,?)',(b'synthetic archive',))
        self.transport.decoder=Mock(return_value=self.text)
        self.transport.sender=Mock(side_effect=AssertionError('verification must never send'))
        result=self.transport.verify(self.phone,self.text,1,attempts=1)
        self.assertEqual((result.state,result.service),('delivered','RCS'))
        self.transport.sender.assert_not_called()
        self.transport.decoder.return_value=self.text+' different'
        self.assertEqual(self.transport.verify(self.phone,self.text,1,attempts=1).state,'unknown')
        self.transport.decoder.side_effect=ValueError('synthetic malformed body')
        self.assertEqual(self.transport.verify(self.phone,self.text,1,attempts=1).state,'unknown')

    def test_review_cannot_attribute_next_years_identical_message_to_old_attempt(self):
        from datetime import datetime, timedelta, timezone
        from app.messages.outbound import MACOS_MESSAGES_EPOCH
        from unittest.mock import Mock
        sent_at=datetime(2026,12,1,9,tzinfo=timezone.utc)
        def ns(at):return int((at-MACOS_MESSAGES_EPOCH).total_seconds()*1_000_000_000)
        with sqlite3.connect(self.path) as db:
            db.execute('ALTER TABLE message ADD COLUMN date INTEGER')
            db.execute('INSERT INTO message VALUES(?,1,\'RCS\',1,1,1,0,?)',(self.text,ns(sent_at+timedelta(days=365))))
        self.transport.sender=Mock(side_effect=AssertionError('no send during review'))
        self.assertEqual(self.transport.verify(self.phone,self.text,1,sent_at=sent_at,attempts=1).state,'unknown')
        with sqlite3.connect(self.path) as db:
            db.execute('INSERT INTO message VALUES(?,1,\'RCS\',1,1,1,0,?)',(self.text,ns(sent_at+timedelta(seconds=2))))
        result=self.transport.verify(self.phone,self.text,1,sent_at=sent_at,attempts=1)
        self.assertEqual((result.state,result.row_id),('delivered',3))
        self.transport.sender.assert_not_called()


if __name__ == "__main__":
    unittest.main()
