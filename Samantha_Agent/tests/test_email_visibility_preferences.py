from __future__ import annotations

import copy
import tempfile
import unittest
from pathlib import Path

from app.cockpit_email_agent import email_agent_overview
from app.email.continuous_agent import ContinuousEmailAgent
from app.email.visibility_preferences import EmailVisibilityPreferences, hidden_low_importance
from tests.test_continuous_email_agent import FakeSource, observed, proposal


class EmailVisibilityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.worker = ContinuousEmailAgent(Path(self.temp.name) / "agent")
        self.message = observed(subject="Nabídka krmiv pro psy 5. 11. 2026")
        self.low = proposal().model_copy(update={"important": False, "reply_draft": ""})
        self.worker.cycle(FakeSource([self.message]), lambda _: self.low)
        self.rules = EmailVisibilityPreferences(self.worker)

    def test_rule_hides_existing_low_mail_and_persists_without_changing_business_state(self):
        before = self.worker.status()
        key = self.rules.remember(self.message.item_id)
        self.assertEqual(self.rules.remember(self.message.item_id), key)
        restarted = ContinuousEmailAgent(self.worker.root)
        state = restarted.status()
        rules = state.pop("visibility_preferences")
        self.assertEqual(len(rules), 1)
        self.assertEqual(state, before)
        self.assertEqual(email_agent_overview(worker=restarted)["hours"], [])
        self.assertEqual(restarted.status()["items"][self.message.item_id]["status"], "hourly_summary")

    def test_cancel_restores_existing_hour_and_can_reactivate_same_rule(self):
        before = email_agent_overview(worker=self.worker)["hours"]
        key = self.rules.remember(self.message.item_id)
        created = self.worker.status()["visibility_preferences"][key]["created_at"]
        self.rules.forget(key)
        EmailVisibilityPreferences(ContinuousEmailAgent(self.worker.root)).forget(key)
        self.assertEqual(email_agent_overview(worker=self.worker)["hours"], before)
        self.assertEqual(email_agent_overview(worker=self.worker)["visibility_preferences"], [])
        self.assertEqual(self.rules.remember(self.message.item_id), key)
        self.assertEqual(self.worker.status()["visibility_preferences"][key]["created_at"], created)

    def test_decoded_display_name_comma_hides_existing_mail_and_cancel_restores_it(self):
        message = observed("2", sender="Jan Novák, Klub dětí <news@example.test>", subject="Klubové novinky")
        self.worker.cycle(FakeSource([message]), lambda _: self.low)
        before = self.worker.status()
        key = self.rules.remember(message.item_id)
        state = self.worker.status()
        rules = state.pop("visibility_preferences")
        self.assertEqual(state, before)
        self.assertEqual(rules[key]["sender"], "news@example.test")
        quoted = copy.deepcopy(before["items"][message.item_id])
        quoted["header"]["sender"] = '"Jan Novák, Klub dětí" <NEWS@example.test>'
        self.assertTrue(hidden_low_importance(quoted, rules))
        view = email_agent_overview(worker=ContinuousEmailAgent(self.worker.root))
        self.assertNotIn(message.item_id, [i for h in view["hours"] for i in h["ids"]])
        self.assertIn(self.message.item_id, [i for h in view["hours"] for i in h["ids"]])
        self.rules.forget(key)
        self.assertIn(message.item_id, [i for h in email_agent_overview(worker=self.worker)["hours"] for i in h["ids"]])

    def test_comma_display_name_does_not_hide_a_second_real_mailbox(self):
        senders = (
            "other@example.test, Jan Novák, Klub dětí <news@example.test>",
            "Jiný <other@example.test>, Jan Novák, Klub dětí <news@example.test>",
            "Jan Novák, Klub dětí <news@example.test>, other@example.test",
            "Skupina: Jan Novák, Klub dětí <news@example.test>;",
            'Jan Novák, Klub dětí <news@example.test> trailing',
            'Jan Novák, Klub dětí <news@example.test, other@example.test>',
            'Jan Novák, Klub dětí <news@example.test>\nBcc: other@example.test',
        )
        for sender in senders:
            self.worker._update(lambda d: d["items"][self.message.item_id]["header"].update(sender=sender))
            with self.subTest(sender=sender), self.assertRaises(ValueError):
                self.rules.remember(self.message.item_id)
        self.assertNotIn("visibility_preferences", self.worker.status())

    def test_sender_scope_is_exact_account_and_address_without_subject_restriction(self):
        self.rules.remember(self.message.item_id)
        state = self.worker.status()
        item = state["items"][self.message.item_id]
        for account, sender, subject, expected in (
            ("account-a", "Jiné jméno <sender@example.test>", "RE: Nabídka krmiv pro psy 6. 11. 2026", True),
            ("account-b", "sender@example.test", self.message.source.subject, False),
            ("account-a", "different@example.test", self.message.source.subject, False),
            ("account-a", "sender@example.test", "Úplně jiná reklamní kampaň", True),
            ("account-a", "sender@example.test", "", True),
            ("account-a", "sender@example.test, other@example.test", self.message.source.subject, False),
        ):
            candidate = copy.deepcopy(item)
            candidate.update(account=account, header={"sender": sender, "subject": subject})
            with self.subTest(account=account, sender=sender, subject=subject):
                self.assertEqual(hidden_low_importance(candidate, state["visibility_preferences"]), expected)

    def test_legacy_rule_stays_narrow_and_new_sender_rule_is_separate_and_reversible(self):
        key = self.rules.remember(self.message.item_id)
        legacy = copy.deepcopy(self.worker.status()['visibility_preferences'][key])
        legacy.pop('scope')
        self.worker._update(lambda d: d.update(visibility_preferences={'legacy': legacy}))
        campaign = observed('2', subject='Zcela nový zimní výprodej')
        self.worker.cycle(FakeSource([campaign]), lambda _: self.low)
        self.assertFalse(hidden_low_importance(self.worker.status()['items'][campaign.item_id], {'legacy': legacy}))
        self.assertTrue(hidden_low_importance(self.worker.status()['items'][self.message.item_id], {'legacy': legacy}))
        new_key = self.rules.remember(campaign.item_id)
        self.assertEqual(self.worker.status()['visibility_preferences']['legacy'], legacy)
        self.assertEqual(self.rules.remember(self.message.item_id), new_key)
        self.assertEqual(len(self.worker.status()['visibility_preferences']), 2)
        self.assertEqual(email_agent_overview(worker=self.worker)['hours'], [])
        self.rules.forget(new_key)
        visible = [i for h in email_agent_overview(worker=self.worker)['hours'] for i in h['ids']]
        self.assertEqual(visible, [campaign.item_id])
        unknown = {**legacy, 'scope': 'unknown-future-scope'}
        self.assertFalse(hidden_low_importance(self.worker.status()['items'][self.message.item_id], {'unknown': unknown}))

    def test_future_messages_are_fully_assessed_and_important_match_remains_visible(self):
        self.rules.remember(self.message.item_id)
        ordinary = observed("2", subject=self.message.source.subject, body="Celá reklama END_LOW")
        important = observed("3", subject=self.message.source.subject, body="x" * 30000 + "URGENT_END")
        unrelated = observed("4", sender="another@example.test", subject="Jiný informační přehled")
        seen = []
        def assess(message):
            seen.append(message.source.body_text)
            return proposal() if message.source.uid == "3" else self.low
        self.worker.cycle(FakeSource([ordinary, important, unrelated]), assess)
        self.assertEqual(len(seen), 3)
        self.assertIn("URGENT_END", seen[1])
        view = email_agent_overview(worker=self.worker)
        self.assertEqual([item["id"] for item in view["cards"]], [important.item_id])
        self.assertEqual([m["id"] for h in view["hours"] for m in h["messages"]], [unrelated.item_id])
        self.assertEqual([i for h in view["hours"] for i in h["ids"]], [unrelated.item_id])
        self.assertEqual(self.worker.status()["sources"]["account-a"]["after_uid"], 4)
        self.worker.cycle(FakeSource([ordinary, important, unrelated]), lambda _: self.fail("No repeated assessment"))

    def test_no_soft_preferences_are_created_or_converted(self):
        self.worker.remember_low_importance(self.message.item_id)
        self.assertTrue(email_agent_overview(worker=self.worker)["hours"])
        self.assertNotIn("visibility_preferences", self.worker.status())
        old = self.worker.status()["importance_preferences"]
        self.rules.remember(self.message.item_id)
        self.assertEqual(self.worker.status()["importance_preferences"], old)

    def test_legacy_subject_rule_is_not_broadened_and_new_sender_rule_deduplicates_campaigns(self):
        from app.email.continuous_agent import _importance_sender, importance_subject_key
        import hashlib
        item = self.worker.status()['items'][self.message.item_id]
        sender = _importance_sender(item['header']['sender'])
        subject = item['header']['subject']; subject_key = importance_subject_key(subject)
        legacy_id = hashlib.sha256(repr((item['account'], sender, subject_key)).encode()).hexdigest()
        legacy = dict(account=item['account'], sender=sender, subject=subject, subject_key=subject_key,
                      active=True, created_at='2026-11-01', updated_at='2026-11-01')
        self.worker._update(lambda d: d.update(visibility_preferences={legacy_id: legacy}))
        other = observed('2', subject='Zimní oblečení ve slevě')
        self.worker.cycle(FakeSource([other]), lambda _: self.low)
        before = self.worker.status(); candidate = before['items'][other.item_id]
        self.assertFalse(hidden_low_importance(candidate, before['visibility_preferences']))
        self.assertEqual(email_agent_overview(worker=self.worker)['visibility_preferences'][0]['scope'], 'subject')
        key = self.rules.remember(self.message.item_id)
        self.assertNotEqual(key, legacy_id)
        self.assertEqual(self.rules.remember(other.item_id), key)
        after = self.worker.status()
        self.assertEqual(after['visibility_preferences'][legacy_id], legacy)
        self.assertEqual(len(after['visibility_preferences']), 2)
        self.assertEqual(after['items'], before['items']); self.assertEqual(after['sources'], before['sources'])
        self.assertTrue(hidden_low_importance(candidate, after['visibility_preferences']))
        self.rules.forget(key)
        restored = self.worker.status()['visibility_preferences']
        self.assertFalse(hidden_low_importance(candidate, restored))
        self.assertTrue(hidden_low_importance(item, restored))

    def test_history_cleanup_retains_rules_linked_sources_and_send_evidence_without_replay(self):
        from app.email.history_cleanup import preview, execute, CONFIRMATION
        self.rules.remember(self.message.item_id)
        linked = observed('2', subject='Zdroj hlídání')
        self.worker.cycle(FakeSource([linked]), lambda _: self.low)
        self.worker.dismiss([self.message.item_id, linked.item_id], action='dismiss')
        def setup(d):
            d['items'][self.message.item_id].update(message={'body_text':'SECRET_BODY'},
                reply={'status':'smtp_sent','body':'SECRET_REPLY','message_b64':'SECRET_MIME',
                       'confirmation_token':'SECRET_TOKEN','receipt':{'status':'smtp_sent'}},
                assessment_history=['SECRET_HISTORY'])
            d['followups']={'source':{'item_id':linked.item_id}}
        self.worker._update(setup); before=self.worker.status(); plan=preview(worker=self.worker)
        self.assertEqual(plan['count'],1); self.assertEqual(plan['protectedFollowupSources'],1)
        args=dict(worker=self.worker,confirmation=CONFIRMATION,fingerprint=plan['fingerprint'],request_id='test-history-cleanup-0001')
        result=execute(**args); after=self.worker.status(); stored=self.worker.repository.path.read_bytes()
        self.assertEqual(result['compacted'],1); self.assertEqual(execute(**args),result)
        self.assertEqual(self.worker.repository.path.read_bytes(),stored)
        compact=after['items'][self.message.item_id]
        self.assertNotIn('SECRET',str(compact)); self.assertEqual(compact['reply']['receipt'],{'status':'smtp_sent'})
        self.assertEqual(compact['status'],'dismissed')
        self.assertEqual(after['items'][linked.item_id],before['items'][linked.item_id])
        for key in ('visibility_preferences','sources','followups'):
            self.assertEqual(after[key],before[key])
        self.worker.cycle(FakeSource([self.message,linked]),lambda _:self.fail('Compacted identity must not be assessed again'))
        self.assertEqual(email_agent_overview(worker=self.worker)['hours'],[])

    def test_history_cleanup_requires_exact_phrase_and_rejects_changed_payload_or_new_links(self):
        from app.email.history_cleanup import preview, execute, CONFIRMATION
        self.worker.dismiss([self.message.item_id],action='dismiss');plan=preview(worker=self.worker)
        args=dict(worker=self.worker,fingerprint=plan['fingerprint'],request_id='test-history-cleanup-0002')
        before=self.worker.status()
        with self.assertRaises(ValueError):execute(confirmation='ano',**args)
        self.assertEqual(self.worker.status(),before)
        self.worker._update(lambda d:d.update(followups={'source':self.message.item_id}))
        changed=self.worker.status()
        with self.assertRaises(ValueError):execute(confirmation=CONFIRMATION,**args)
        self.assertEqual(self.worker.status(),changed)
        self.assertEqual(preview(worker=self.worker)['count'],0)

    def test_history_cleanup_protects_uncertain_sends_and_keeps_archive_listing(self):
        from app.email.history_cleanup import preview,execute,CONFIRMATION
        self.worker.dismiss([self.message.item_id],action='dismiss')
        self.worker._update(lambda d:d['items'][self.message.item_id].update(reply={'status':'delivery_unknown'}))
        self.assertEqual(preview(worker=self.worker)['protectedUncertainReplies'],1)
        self.assertEqual(preview(worker=self.worker)['count'],0)
        self.worker._update(lambda d:d['items'][self.message.item_id].update(reply={'status':'smtp_sent'},receipt={'archive':'saved'}))
        before=email_agent_overview(worker=self.worker)['archived'];plan=preview(worker=self.worker)
        execute(worker=self.worker,confirmation=CONFIRMATION,fingerprint=plan['fingerprint'],request_id='test-history-cleanup-0003')
        after=email_agent_overview(worker=self.worker)['archived']
        self.assertEqual(after[0]['header'],before[0]['header'])
        self.assertEqual(after[0]['proposal']['metadata'],before[0]['proposal']['metadata'])

    def test_important_failed_or_missing_verdict_cannot_teach_or_hide(self):
        for status, important in (("awaiting_confirmation", True), ("analysis_failed", False), ("hourly_summary", None)):
            self.worker._update(lambda d: d["items"][self.message.item_id].update(
                status=status, proposal={"important": important}))
            with self.subTest(status=status, verdict=important), self.assertRaises(ValueError):
                self.rules.remember(self.message.item_id)
        self.assertNotIn("visibility_preferences", self.worker.status())
        self.assertFalse(hidden_low_importance(self.worker.status()["items"][self.message.item_id], {}))

    def test_sender_rule_accepts_empty_subject_but_rejects_ambiguous_sender_atomically(self):
        before = self.worker.status()
        self.worker._update(lambda d: d["items"][self.message.item_id]["header"].update(sender="a@example.test, b@example.test"))
        with self.assertRaises(ValueError): self.rules.remember(self.message.item_id)
        self.assertNotIn("visibility_preferences", self.worker.status())
        self.worker._update(lambda d: d["items"][self.message.item_id]["header"].update(sender="sender@example.test", subject=""))
        key = self.rules.remember(self.message.item_id)
        self.assertEqual(self.worker.status()['visibility_preferences'][key]['scope'], 'sender')
        self.assertEqual(self.worker.status()["sources"], before["sources"])


if __name__ == "__main__":
    unittest.main()
