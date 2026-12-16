"""Private, synthetic regression cases. No Gmail, user files, or model calls."""
import base64
import io
import json
import unittest
from contextlib import nullcontext
from email import policy
from email.parser import BytesParser
from email.utils import formatdate
from types import SimpleNamespace
from unittest.mock import Mock, patch

from PIL import Image
from app.communication import agent_roles
from app.samantha_mail import illustration, terra, MailError
from app.file_persistence import atomic_write_json
from app.samantha_mail.http import MailRoutes
from app.samantha_mail.local import issue
from tests.test_samantha_mail import ADDRESS, ReplyFixture

OWNER = "other-owner@example.test"
BRIEF = "Podzimní sad v ranním světle"
CAPTION = "Posílám ti malý kousek podzimu."


def answer(**kw):
    data = dict(kind="request", summary="Prosba o kresbu", decision="reply", reason="Chce kresbu",
                important=False, proposal="", handling="routine", receipt="message",
                deliverable="image", image_brief=BRIEF)
    data.update(kw)
    return terra.validate(json.dumps(data), True)


def png(size=160):
    file = io.BytesIO()
    Image.new("RGB", (size, size), "green").save(file, format="PNG")
    return base64.b64encode(file.getvalue()).decode()


def unpack(envelope):
    return BytesParser(policy=policy.default).parsebytes(base64.urlsafe_b64decode(envelope["raw"]))


class DecisionTests(unittest.TestCase):
    def test_explicit_result_takes_precedence_over_a_routine_ack(self):
        for kind, receipt in (("image","solution"),("solution","solution"),("information","information")):
            result = answer(deliverable=kind, proposal="Hotovo", decision="no_reply")
            self.assertEqual((result["decision"],result["receipt"],result["proposal"]), ("reply",receipt,""))
        self.assertEqual(answer(deliverable="none",kind="wish")["receipt"],"message")

    def test_skip_and_review_never_authorize_an_image(self):
        for change in (dict(handling="blocked"), dict(decision="review"), dict(receipt="skip")):
            result = answer(**change)
            self.assertEqual((result["deliverable"], result["receipt"], result["image_brief"]),
                             ("none","skip",""))
        for bad in ("", "site https://example.test", "some@example.test", "x"*241, "two\nlines"):
            self.assertEqual(answer(image_brief=bad)["deliverable"],"solution")

    def test_image_turn_uses_bound_chatgpt_no_other_tools_or_identifiers(self):
        client = Mock()
        role = agent_roles.load_role(role=agent_roles.EMAIL_ROLE)
        choice = next(x for x in role["approved_models"] if x["model"] == role["preferred_model"])
        client.list_models.return_value = [dict(model=choice["model"], supportedReasoningEfforts=[
            {"reasoningEffort": choice["reasoning_effort"]}])]
        client.read_effective_config.return_value = {"mcp_servers": {"mail": {}}}
        user = {"type":"chatgpt","email":ADDRESS}
        client.transport.request.side_effect = lambda name, args: {"account":user} if name=="account/read" else {"data":[]}
        client.start_thread.return_value = "empty"
        output = SimpleNamespace(delivered=True, answer=CAPTION, generated_images=[{"result":png()}])
        client.send_text.return_value = output
        driver = terra.Terra(lambda: nullcontext(client))
        binding = driver.binding()
        check = Mock()
        caption, image = illustration.generate(driver,binding,BRIEF,check)
        self.assertEqual(caption,CAPTION)
        self.assertEqual(Image.open(io.BytesIO(image)).format,"JPEG")
        check.assert_called_once()
        opts = client.start_thread.call_args.kwargs
        self.assertTrue(opts["ephemeral"])
        config = opts["config_overrides"]
        self.assertTrue(config["features.image_generation"])
        for k in ("features.shell_tool","features.apps","features.memories","mcp_servers.mail.enabled"):
            self.assertFalse(config[k])
        self.assertFalse(config["permissions"][opts["permission_profile"]]["network"]["enabled"])
        self.assertEqual(json.loads(client.send_text.call_args.kwargs["text"]),{"scene":BRIEF})
        output.generated_images *= 2
        with self.assertRaises(MailError):
            illustration.generate(driver,binding,BRIEF,check)
        user["email"] = OWNER
        with self.assertRaises(MailError):
            illustration.generate(driver,binding,BRIEF,check)
        self.assertEqual(client.send_text.call_count,2)

    def test_no_arbitrary_data_or_oversize(self):
        for content in (png(32), base64.b64encode(b"not an image").decode(), "!"*15, "A"*12_000_001):
            with self.assertRaises((OSError,ValueError,MailError)):
                illustration.jpeg(content)


class PictureTests(ReplyFixture):
    def setUp(self):
        super().setUp()
        self.api.address = ADDRESS
        self.patchOwner = patch("app.email.config.load_seznam_mail_config",return_value=SimpleNamespace(address=OWNER))
        self.patchCloud = patch("app.email.config.load_icloud_mail_config",
                                return_value=SimpleNamespace(address=self.group["copy"]))
        for p in (self.patchOwner,self.patchCloud):
            p.start()
            self.addCleanup(p.stop)
        self.command = self.mail.command
        self.command("receipts_on",fields={"confirm":True})
        self.generator = Mock(return_value=(CAPTION,illustration.jpeg(png())))
        self.mail.pictures.generate = self.generator
        self.model.read.side_effect = self.image_request
        self.tail = [{"id":"new"}]
        self.writer.thread.side_effect = lambda tid: {"id":tid,"messages":self.tail}
        self.writer.send.side_effect = self.send

    def send(self,envelope):
        self.writer.sent.return_value = dict(envelope,id="sent",labelIds=["SENT"])
        self.tail.append({"id":"sent"})
        return "accepted"

    def image_request(self,binding,source,claim):
        claim()
        return answer(handling="chatgpt" if source["family"] else "routine")

    def trust(self):
        setup = self.command("owners_preview")
        self.assertEqual(set(setup["addresses"]),{OWNER,self.group["copy"]})
        self.command("owners_on",fields={"confirm":True,"fingerprint":setup["fingerprint"]})

    def auto(self):
        preview = self.command("pictures_preview")
        self.assertEqual((preview["limit"], preview["window_seconds"]), (3, 3600))
        self.command("pictures_on", fields={"confirm":True, "fingerprint":preview["fingerprint"],
                                           "limit":preview["limit"], "window_seconds":preview["window_seconds"]})

    def start_picture(self):
        return self.command("picture_start",self.new()["ref"],fields={"brief":BRIEF,"confirm":True})

    def test_owner_auto_image_after_ack_is_second_message_same_thread_without_cc(self):
        self.trust()
        self.auto()
        self.receive(OWNER)
        self.advance()
        self.assertTrue(self.model.read.call_args.args[1]["owner"])
        self.assertNotIn(OWNER,json.dumps(self.model.read.call_args.args[1]))
        self.generator.assert_called_once()
        self.assertEqual(self.generator.call_args.args[2],BRIEF)
        self.assertEqual(self.writer.send.call_count,2)
        ack, final = [call.args[0] for call in self.writer.send.call_args_list]
        self.assertIn("Řešení", unpack(ack).get_content())
        self.assertEqual(ack["threadId"],final["threadId"])
        msg = unpack(final)
        self.assertEqual(msg["To"],OWNER)
        self.assertIsNone(msg["Cc"])
        self.assertIsNone(msg["Bcc"])
        self.assertEqual(msg["In-Reply-To"],"<case-1@example.test>")
        self.assertIn("Mílo",msg.get_body().get_content())
        self.assertIn(CAPTION,msg.get_body().get_content())
        image, = msg.iter_attachments()
        self.assertEqual(image.get_filename(),"samantha.jpg")
        self.assertEqual(image.get_content_type(),"image/jpeg")
        self.assertEqual(image.get_payload(decode=True), self.generator.return_value[1])
        self.assertFalse(self.new()["task"])
        self.assertEqual(self.new()["delivery"],"accepted")
        self.advance()
        self.generator.assert_called_once()
        self.assertEqual(self.writer.send.call_count,2)
        for file in ("index.json","deliveries.json"):
            raw=(self.root / file).read_text()
            for piece in (BRIEF,CAPTION,base64.b64encode(self.generator.return_value[1]).decode()):
                self.assertNotIn(piece,raw)

    def test_owner_portrait_decision_notifies_once_and_keeps_task_open(self):
        self.trust()
        self.auto()
        def needs_owner(binding, source, claim):
            self.assertTrue(source["owner"])
            claim()
            return answer(deliverable="solution", handling="owner_reply", image_brief="")
        self.model.read.side_effect = needs_owner
        self.receive(OWNER)
        self.advance()
        self.advance()
        row = self.new()
        self.assertTrue(row["task"] and row["attention"])
        self.assertEqual((row["receipt"], row["receipt_kind"], row["delivery"]), ("accepted","solution",""))
        self.assertFalse(self.mail._load().get("picture_attempts"))
        self.generator.assert_not_called()
        self.writer.send.assert_called_once()
        self.notice.assert_called_once_with()

    def test_family_still_gets_required_copy(self):
        self.activate()
        self.auto()
        self.receive()
        self.advance()
        self.assertEqual(self.writer.send.call_count,2)
        for call in self.writer.send.call_args_list:
            self.assertEqual(unpack(call.args[0])["Cc"],self.group["copy"])
        self.assertFalse(self.new()["task"])

    def prepare_rewritten_receipt(self, *, pinned=False):
        self.trust()
        if pinned:
            self.writer.accepted_id = "sent"
        self.receive(OWNER)
        self.advance()
        receipt = self.writer.sent.return_value
        message = unpack(receipt)
        message.replace_header("Message-ID", "<changed@mail.gmail.com>")
        receipt["raw"] = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return receipt

    def test_existing_receipt_with_rewritten_gmail_id_supports_a_single_result(self):
        self.prepare_rewritten_receipt()
        self.start_picture()
        self.assertEqual(self.writer.sent.call_args.kwargs, {"gmail_id":"sent"})
        self.assertEqual(self.new()["picture"], "ready")
        self.generator.assert_called_once()
        self.writer.send.assert_called_once()

    def test_pinned_gmail_receipt_can_be_stamped_one_second_later(self):
        receipt = self.prepare_rewritten_receipt(pinned=True)
        message = unpack(receipt)
        message.replace_header("Date", formatdate(self.now + 1, usegmt=True))
        receipt["raw"] = base64.urlsafe_b64encode(message.as_bytes()).decode()
        self.start_picture()
        self.assertEqual(self.new()["picture"], "ready")
        self.generator.assert_called_once()
        self.writer.send.assert_called_once()

    def test_receipt_clock_exception_is_bound_to_provider_id_time_and_proof(self):
        receipt = self.prepare_rewritten_receipt(pinned=True)
        out = self.mail.outbox
        key = out.key(self.mail._load(), "new", receipt=True)
        record = out.records(self.mail)[key]
        for delta, pin, alter in [(1, None, False), (1, "wrong", False), (1, record["gmail_id"], True),
                                  (-1, record["gmail_id"], False), (2, record["gmail_id"], False)]:
            with self.subTest(delta=delta, pin=bool(pin), alter=alter):
                message = unpack(receipt)
                message.replace_header("Date", formatdate(self.now + delta, usegmt=True))
                if alter:
                    message.set_content("Změněná zpráva.")
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
                self.writer.sent.return_value = dict(receipt, raw=raw)
                self.assertIsNone(out._matching_sent(self.writer, dict(record, gmail_id=pin), receipt_id="sent"))

    def test_rewritten_id_cannot_turn_uncertain_post_into_accepted_receipt(self):
        self.prepare_rewritten_receipt()
        out = self.mail.outbox
        key = out.key(self.mail._load(), "new", receipt=True)
        record = dict(out.records(self.mail)[key], state="unknown")
        self.assertIsNone(out._matching_sent(self.writer, record))
        self.assertIsNone(out._matching_sent(self.writer, record, receipt_id="sent"))

    def test_rewritten_receipt_requires_same_content_time_auto_headers_and_pinned_id(self):
        receipt = self.prepare_rewritten_receipt(pinned=True)
        for field, value in (("Message-ID","<other@example.test>"), ("To",ADDRESS),
                             ("Date","Fri, 01 Jan 2021 12:00:00 +0000"), ("Auto-Submitted","no"),
                             ("In-Reply-To","<unrelated@example.test>"), ("text","different")):
            with self.subTest(field=field):
                message = unpack(receipt)
                if field == "text":
                    message.set_content(value)
                else:
                    message.replace_header(field, value)
                raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
                self.writer.sent.return_value = dict(receipt, raw=raw)
                with self.assertRaisesRegex(MailError, "changed"):
                    self.start_picture()
        self.tail[-1] = {"id":"substitute"}
        self.writer.sent.return_value = dict(receipt, id="substitute")
        with self.assertRaisesRegex(MailError, "changed"):
            self.start_picture()
        self.generator.assert_not_called()
        self.writer.send.assert_called_once()

    def test_new_reply_while_loading_receipt_prevents_generation(self):
        self.prepare_rewritten_receipt(pinned=True)
        def append_reply(*args, **kwargs):
            self.tail.append({"id":"newer"})
            return self.writer.sent.return_value
        self.writer.sent.side_effect = append_reply
        with self.assertRaisesRegex(MailError, "changed"):
            self.start_picture()
        self.generator.assert_not_called()
        self.writer.send.assert_called_once()

    def test_legacy_recovery_independent_of_receipt_then_manual_preview_approval(self):
        self.model.read.side_effect = self.answer
        self.receive(OWNER)
        self.advance()
        self.assertFalse(self.new()["task"])
        self.trust()
        ref = self.new()["ref"]
        self.command("open_task",ref,fields={"confirm":True})
        self.assertTrue(self.new()["task"])
        self.start_picture()
        self.writer.send.assert_called_once()
        self.assertEqual(self.new()["picture"],"ready")
        self.assertNotIn(CAPTION,json.dumps(self.mail.status(),ensure_ascii=False))
        preview = self.command("picture_preview",ref,fields={})
        self.assertEqual(base64.b64decode(preview["jpeg"]),self.generator.return_value[1])
        self.assertEqual(preview["recipient"],OWNER)
        fields={"confirm":True,"approval":preview["approval"]}
        self.command("picture_send",ref,fields=fields)
        self.assertEqual(self.writer.send.call_count,2)
        self.assertFalse(self.new()["task"])
        with self.assertRaises(MailError):
            self.command("picture_send",ref,fields=fields)
        self.model.read.assert_called_once()
        self.assertEqual(self.writer.send.call_count,2)

    def test_ordinary_sender_no_auto_even_if_manually_paired(self):
        self.trust()
        self.auto()
        self.receive()
        self.advance()
        self.assertTrue(self.new()["task"])
        self.assertFalse(self.new()["is_owner"])
        with self.assertRaises(MailError):
            self.start_picture()
        self.writer.send.assert_called_once()
        self.generator.assert_not_called()

    def test_changed_thread_at_approval_blocks_send(self):
        self.trust()
        self.receive(OWNER)
        self.advance()
        self.start_picture()
        ref=self.new()["ref"]
        preview=self.command("picture_preview",ref,fields={})
        self.tail.append({"id":"newer"})
        with self.assertRaisesRegex(MailError,"changed"):
            self.command("picture_send",ref,fields={"approval":preview["approval"],"confirm":True})
        self.writer.send.assert_called_once()
        self.assertTrue(self.new()["task"])

    def test_failed_authentication_never_enables_owner(self):
        self.trust()
        self.auto()
        self.receive(OWNER,{"Authentication-Results":None})
        self.advance()
        self.assertFalse(self.new()["is_owner"] or self.new()["paired"])
        self.assertTrue(self.new()["task"])
        self.generator.assert_not_called()
        self.writer.send.assert_not_called()

    def test_revoke_or_reconfigure_mid_generation_cancels(self):
        self.trust()
        self.auto()
        self.receive(OWNER)
        def revoke(*args):
            self.command("pictures_off")
            return self.generator.return_value
        self.generator.side_effect = revoke
        self.advance()
        self.writer.send.assert_called_once()
        self.assertTrue(self.new()["task"])
        self.assertFalse(self.mail.status()["pictures"])
        self.assertFalse(self.mail.pictures.cache)

    def test_uncertain_generation_no_retry_even_manual(self):
        self.trust()
        self.auto()
        self.receive(OWNER)
        self.generator.side_effect=TimeoutError
        self.advance()
        self.advance()
        self.generator.assert_called_once()
        self.assertEqual(self.new()["picture"],"unknown")
        with self.assertRaises(MailError):
            self.start_picture()
        self.writer.send.assert_called_once()

    def test_reconcile_requires_matching_attachment_bytes(self):
        self.trust()
        self.auto()
        self.receive(OWNER)
        def send(envelope):
            self.send(envelope)
            return "unknown" if unpack(envelope).is_multipart() else "accepted"
        self.writer.send.side_effect=send
        self.advance()
        self.assertEqual(self.new()["delivery"],"unknown")
        self.assertTrue(self.new()["task"])
        exact=self.writer.sent.return_value
        altered=unpack(exact)
        part, = altered.iter_attachments()
        part.set_payload(base64.b64encode(b"other").decode())
        self.writer.sent.return_value=dict(exact,raw=base64.urlsafe_b64encode(altered.as_bytes()).decode())
        ref=self.new()["ref"]
        self.command("check_sent",ref,fields={})
        self.assertTrue(self.new()["task"])
        self.writer.sent.return_value=exact
        self.command("check_sent",ref,fields={})
        self.assertFalse(self.new()["task"])
        self.assertEqual(self.writer.send.call_count,2)

    def test_request_lands_in_queue_even_if_receipts_disabled(self):
        self.command("receipts_off")
        self.receive(OWNER)
        self.advance()
        self.assertTrue(self.new()["task"])
        self.assertFalse(self.new()["receipt"])
        self.writer.send.assert_not_called()
        self.generator.assert_not_called()

    def test_request_fallback_when_assessment_disagrees_with_itself(self):
        self.model.read.side_effect=lambda *a: dict(self.answer(*a),kind="request",deliverable="none")
        self.receive(OWNER)
        self.advance()
        self.assertTrue(self.new()["task"])
        self.assertEqual(self.new()["receipt_kind"],"message")
        self.generator.assert_not_called()

    def test_session_and_request_shape_reject_address_and_file_injection(self):
        routes = MailRoutes(self.mail, clock=lambda:self.now)
        token = routes.execute({"action":"unlock","code":issue(self.root,clock=lambda:self.now)}, "")["session"]
        preview = routes.execute({"action":"owners_preview"},token)["operation"]
        with self.assertRaises(MailError):
            routes.execute({"action":"owners_on","fingerprint":"changed","confirm":True},token)
        with self.assertRaises(MailError):
            routes.execute({"action":"owners_on","fingerprint":preview["fingerprint"],"confirm":True,
                            "address":"other@example.test"},token)
        self.assertFalse(self.mail.status()["owners"])
        self.trust()
        self.receive(OWNER)
        self.advance(3600)
        with self.assertRaisesRegex(MailError, "forbidden"):
            routes.execute({"action":"status"},token)
        token = routes.execute({"action":"unlock","code":issue(self.root,clock=lambda:self.now)}, "")["session"]
        cmd=dict(action="picture_start",ref=self.new()["ref"],brief=BRIEF,confirm=True)
        for option in (dict(confirm=1),dict(recipient=OWNER), dict(path="/tmp/image"), dict(brief="http://bad")):
            with self.assertRaisesRegex(MailError, "invalid"):
                routes.execute({**cmd,**option}, token)
        routes.execute({"action":"lock"},token)
        with self.assertRaises(MailError):
            routes.execute(cmd,token)
        self.generator.assert_not_called()

    def test_changed_approval_or_timed_out_candidate_cannot_be_sent(self):
        self.trust()
        self.receive(OWNER)
        self.advance()
        self.start_picture()
        ref = self.new()["ref"]
        preview = self.command("picture_preview",ref,fields={})
        job = next(iter(self.mail.pictures.cache))
        self.mail.pictures.cache[job] = ("Jiná věta.", self.generator.return_value[1])
        fields = {"approval":preview["approval"],"confirm":True}
        with self.assertRaisesRegex(MailError,"changed"):
            self.command("picture_send",ref,fields=fields)
        self.now += 3601
        self.assertEqual(self.new()["picture"],"expired")
        with self.assertRaises(MailError):
            self.command("picture_preview",ref,fields={})
        self.assertFalse(self.mail.pictures.cache)
        self.writer.send.assert_called_once()

    def test_no_auto_for_message_received_before_enable(self):
        self.trust()
        self.receive(OWNER)
        self.advance(120)
        self.auto()
        self.advance(180)
        self.assertTrue(self.new()["task"])
        self.generator.assert_not_called()

    def test_limit_is_part_of_the_approval(self):
        self.trust()
        current = self.command("pictures_preview")
        with patch("app.samantha_mail.pictures.AUTO_LIMIT", 1):
            preview = self.command("pictures_preview")
        old_client = {"confirm":True, "fingerprint":current["fingerprint"]}
        for fields in (old_client, dict(old_client, limit=3, window_seconds=86400),
                       dict(old_client, limit=4, window_seconds=3600),
                       dict(old_client, limit=3, window_seconds=3600, fingerprint=preview["fingerprint"])):
            with self.assertRaisesRegex(MailError, "invalid"):
                self.command("pictures_on", fields=fields)
        self.assertFalse(self.mail.status()["pictures"])

    def seed_attempts_before_check(self, oldest_age):
        self.trust()
        self.auto()
        self.receive(OWNER)
        data = self.mail._load()
        attempts = [self.now + 300 - oldest_age, self.now-30, self.now-10]
        data["picture_attempts"] = attempts
        atomic_write_json(self.mail.path, data)
        self.advance(300)
        return attempts

    def test_three_in_rolling_hour_prevent_extra_charge(self):
        attempts = self.seed_attempts_before_check(3599.5)
        self.assertTrue(self.new()["task"])
        self.assertEqual(self.mail._load()["picture_attempts"], attempts)
        self.generator.assert_not_called()
        self.writer.send.assert_called_once()

    def test_slot_reopens_at_exactly_sixty_minutes(self):
        attempts = self.seed_attempts_before_check(3600)
        self.assertEqual(self.mail._load()["picture_attempts"], attempts[1:] + [self.now])
        self.generator.assert_called_once()
        self.assertEqual(self.writer.send.call_count, 2)
        self.assertFalse(self.new()["task"])

    def test_uncertain_ack_never_starts_generation(self):
        self.trust()
        self.auto()
        self.writer.send.side_effect=TimeoutError
        self.receive(OWNER)
        self.advance()
        self.assertTrue(self.new()["task"])
        self.assertEqual(self.new()["receipt"],"unknown")
        self.generator.assert_not_called()
        self.writer.send.assert_called_once()

    def test_changing_recipient_after_generation_prevents_delivery(self):
        self.trust()
        self.auto()
        self.receive(OWNER)
        def change(*args):
            self.messages["new"]["payload"]["headers"][0]["value"] = "stranger@example.test"
            return self.generator.return_value
        self.generator.side_effect=change
        self.advance()
        self.writer.send.assert_called_once()
        self.assertTrue(self.new()["task"])
