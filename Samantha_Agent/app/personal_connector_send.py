"""One locally authorized native send, with durable no-replay receipts.

Only trusted local control may call confirm_send. Neither SDK nor MCP can
supply the confirmation. A timeout/crash never turns into another send.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import stat
import subprocess
from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.personal_connector import ConnectorError
from app import personal_connector_policy as policy
from app import personal_connector_receipts as receipts
from app.personal_connector_whatsapp import PersonalWhatsApp, check_id, encoded, fingerprint


_SELECTION_HINTS = {
    'activation': 'WhatsApp se nepodařilo bezpečně přenést do popředí.',
    'window_restore': 'Nelze bezpečně obnovit okno WhatsAppu. Zkontroluj jeho stav na Macu.',
    'selection_focus': 'Při výběru kontaktu nelze potvrdit zaměření WhatsAppu.',
    'selection_rejected': 'WhatsApp nepotvrdil stisk řádku vlastního kontaktu.',
    'selection_no_effect': 'WhatsApp potvrdil stisk, ale výběr kontaktu zůstal otevřený.',
    'selection_return': 'Po zavření výběru nebyl potvrzen vlastní chat a prázdný editor.',
}

_ATTACHMENT_HINTS = {
    'attachment_picture': 'Mac nemůže bezpečně zkontrolovat obraz náhledu. Ověř oprávnění k záznamu obrazovky a formát fotky.',
    'attachment_clipboard_focus': 'Před vložením obrázku nelze potvrdit prázdné pole správného chatu.',
    'attachment_clipboard': 'Před vložením obrázku selhala kontrola schránky, souboru nebo oprávnění.',
    'attachment_busy': 'V okně WhatsAppu už byl otevřený jiný dialog. Zůstal beze změny.',
    'attachment_panel': 'Nepodařilo se ověřit nové okno pro výběr přílohy ve WhatsAppu.',
    'attachment_path_dialog': 'macOS nepotvrdil aktivní pole pro cestu k příloze.',
    'attachment_path_value': 'V poli pro výběr přílohy se nepodařilo ověřit přesnou cestu.',
    'attachment_path_confirm': 'macOS nepotvrdil přechod k požadované příloze.',
    'attachment_selection': 'Ve výběru souborů nelze ověřit požadované přílohy.',
    'attachment_revalidate': 'Závěrečná kontrola přílohy nebo oprávnění před otevřením selhala.',
}

_UNCERTAIN_PHOTO_STAGES = frozenset({'clipboard_preview','clipboard_caption','clipboard_send'})


def _selection_diagnostic(value):
    # Never retain arbitrary native output, UI labels, numbers or messages.
    stage = value.get('stage')
    if isinstance(stage, str) and (stage in _SELECTION_HINTS or stage in _ATTACHMENT_HINTS):
        return {'stage': stage}
    return {}


class NativeWhatsAppTransport:
    def __init__(self, root):
        self.binary=Path(root)/'native/whatsapp-sender'
        # Swift resolves the SDK root from its own path. Both executables
        # must live directly in native/, never in the staging subdirectory.
        self.photo_binary=self.binary.with_name('whatsapp-sender-photo')
        self.photo_proof=self.binary.with_name('photo-acceptance.json')

    def _target(self, text_only, extra):
        # Requirements are computed by the SDK from the authorized draft.
        # Never choose a path supplied by a caller or an acceptance file.
        if not text_only and set(extra) <= {'autonomous'}:
            for path in (self.photo_proof, self.photo_binary):
                try:
                    path.lstat()  # A dangling link is an invalid installation too.
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    raise ConnectorError('ADAPTER_NOT_VERIFIED','Nelze ověřit adaptér fotografií.') from exc
                return self.photo_binary, self.photo_proof
        return self.binary, self.binary.with_name('acceptance.json')

    @staticmethod
    def _private_pair(binary, proof):
        folder = binary.parent
        if folder.is_symlink() or folder.stat().st_uid != os.getuid() or folder.stat().st_mode & 0o022:
            return False
        for path in (binary, proof):
            entry = path.lstat()
            if (not stat.S_ISREG(entry.st_mode) or entry.st_uid != os.getuid()
                    or entry.st_nlink != 1 or entry.st_mode & 0o077):
                return False
        return True

    def preflight(self):
        if not self.binary.is_file() or self.binary.is_symlink() or not os.access(self.binary,os.X_OK):
            return {}
        try:
            run = subprocess.run([str(self.binary),'--preflight'], capture_output=True, text=True, timeout=5)
            data = json.loads(run.stdout)
            if run.returncode == 0 and isinstance(data, dict):
                return {k: data.get(k) is True for k in ('app_installed','app_running','can_launch',
                                                         'ax_trusted','session_ready')}
        except (OSError,ValueError,subprocess.TimeoutExpired):
            pass
        return {}

    def check_self(self):
        """Local identity diagnostic. No message, destination, credentials or grants."""
        status = self.preflight()
        if not all(status.get(key) for key in ('session_ready','app_running','ax_trusted')):
            raise ConnectorError('GUI_UNAVAILABLE','Otevři na odemčeném Macu WhatsApp a vyber Moje poznámky (Vy).')
        try:
            run = subprocess.run([str(self.binary), '--check-self'], stdin=subprocess.DEVNULL,
                                 capture_output=True, text=True, timeout=60, check=False)
            reply = json.loads(run.stdout)
        except (OSError, ValueError, subprocess.TimeoutExpired):
            reply = None
        if (not isinstance(reply, dict) or run.returncode != 0 or reply.get('self_verified') is not True
                or type(reply.get('sends_performed')) is not int or reply['sends_performed'] != 0):
            stage = reply.get('stage') if isinstance(reply,dict) else None
            hint = 'Otevři Moje poznámky (Vy) a nech WhatsApp v popředí.'
            if isinstance(stage, str) and stage in _SELECTION_HINTS:
                hint = _SELECTION_HINTS[stage]
            elif stage in ('profile','settings','open_profile','number','number_field','back','settings_close','settings_return'):
                hint = 'Kontrola se zastavila v nastavení profilu. Vrať se do vlastního chatu.'
            elif stage in ('picker','picker_search','result','selection'):
                hint = 'Vyhledání vlastního čísla v nabídce Nový chat se nepodařilo ověřit.'
            elif stage in ('info','card','return'):
                hint = 'Nepodařilo se potvrdit údaje na kartě vlastního kontaktu.'
            raise ConnectorError('SELF_UNVERIFIED','Vlastní chat nelze bezpečně určit. '+hint)
        return {'self_verified':True,'sends_performed':0}

    def available(self, *, text_only=False, extra=()):
        try:
            self.require_ready(text_only=text_only, extra=extra)
            return True
        except ConnectorError:
            return False

    def require_ready(self, *, text_only=False, extra=()):
        """Distinguish local acceptance from access to the active desktop."""
        return self._checked_target(text_only=text_only, extra=extra)[1]

    def _checked_target(self, *, text_only, extra):
        binary,proof = self._target(text_only, extra)
        single = binary == self.photo_binary
        if not single and (not binary.is_file() or binary.is_symlink() or not os.access(binary,os.X_OK)):
            raise ConnectorError('GUI_UNAVAILABLE','Místní adaptér pro WhatsApp není dostupný.')
        required = ['text_composer_verified' if text_only else 'attachment_preview_verified']
        required.extend(key+'_verified' for key in extra)
        try:
            if single and (not self._private_pair(binary, proof) or not os.access(binary,os.X_OK)):
                raise ValueError('Invalid photo installation')
            value = json.loads(proof.read_text()) if proof.is_file() and not proof.is_symlink() else None
            if (not isinstance(value,dict) or not all(value.get(key) is True for key in required)
                    or (single and value.get('scope') != 'single_photo')
                    or value.get('binary_sha256') != hashlib.sha256(binary.read_bytes()).hexdigest()):
                value = None
        except (OSError,ValueError):
            value = None
        if value is None:
            raise ConnectorError('ADAPTER_NOT_VERIFIED','Pro zvolený způsob odeslání chybí platné ověření adaptéru.')
        try:
            result = subprocess.run([str(binary),'--preflight'],capture_output=True,text=True,timeout=5,check=False)
            status = json.loads(result.stdout) if result.returncode == 0 else None
        except (OSError,ValueError,TypeError,subprocess.TimeoutExpired):
            status = None
        if not isinstance(status,dict):
            raise ConnectorError('GUI_UNAVAILABLE','Nepodařilo se zjistit stav místního WhatsAppu.')
        if status.get('app_running') is not True and status.get('can_launch') is not True:
            raise ConnectorError('WHATSAPP_UNAVAILABLE','Aplikaci WhatsApp nelze otevřít.')
        version = status.get('whatsapp_version')
        if not isinstance(version,str) or version in ('','unknown') or value.get('whatsapp_version') != version:
            raise ConnectorError('ADAPTER_NOT_VERIFIED','Pro tuto verzi aplikace WhatsApp chybí ověření adaptéru.')
        if status.get('ax_trusted') is not True:
            raise ConnectorError('ACCESSIBILITY_UNAVAILABLE','Adaptér nemá přístup ke zpřístupnění macOS.')
        if extra and status.get('session_ready') is not True:
            raise ConnectorError('MAC_SESSION_UNAVAILABLE','Je potřeba aktivní odemčená relace Macu.')
        if single:
            if 'photo_capture_ready' in status and status['photo_capture_ready'] is not True:
                raise ConnectorError('ATTACHMENT_PICTURE', _ATTACHMENT_HINTS['attachment_picture'])
            try:
                if (not self._private_pair(binary, proof) or json.loads(proof.read_text()) != value
                        or hashlib.sha256(binary.read_bytes()).hexdigest() != value['binary_sha256']):
                    raise ValueError('Photo installation changed')
            except (OSError,ValueError) as exc:
                raise ConnectorError('ADAPTER_NOT_VERIFIED','Ověření adaptéru fotografií se změnilo.') from exc
        return binary, version

    def __call__(self, payload):
        binary, _ = self._checked_target(text_only='file' not in payload, extra=payload.get('requirements',()))
        if binary == self.photo_binary and (not payload.get('phone') or 'group_id' in payload
                or 'group' in payload or payload.get('files') != [
                    {'file':payload.get('file'), 'sha256':payload.get('sha256')}]):
            raise ConnectorError('ADAPTER_NOT_VERIFIED','Adaptér vyžaduje jedinou fotografii v přímém chatu.')
        try:
            result=subprocess.run([str(binary)],input=encoded(payload),text=True,
                                  capture_output=True,timeout=60,check=False)
        except (OSError,subprocess.TimeoutExpired):
            return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
        try:value=json.loads(result.stdout)
        except (ValueError,TypeError):return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
        # Never pass UI dumps, phone numbers or arbitrary stdout to the caller.
        if result.returncode or not isinstance(value,dict):
            return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
        # Only the native adapter's post-effect branch emits this exact envelope.
        # Neither a killed process nor malformed output proves an attempted send.
        uncertain = {'state':'unknown','error':'UNKNOWN_SEND_STATE','retry_allowed':False}
        if 'file' in payload and isinstance(value.get('stage'),str) and value['stage'] in _UNCERTAIN_PHOTO_STAGES:
            uncertain['stage'] = value['stage']
        if 'photo_press' in value:
            marker = value['photo_press']
            if (binary != self.photo_binary or uncertain.get('stage') != 'clipboard_send'
                    or not isinstance(marker,dict) or set(marker) != {'at','request_id','sha256'}
                    or type(marker['at']) is not float or not math.isfinite(marker['at'])
                    or marker['request_id'] != payload['request_id'] or marker['sha256'] != payload['sha256']
                    or value != {**uncertain,'photo_press':marker} or value['retry_allowed'] is not False):
                return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
            return {**uncertain, 'native_uncertain':True, 'photo_pressed_at':marker['at']}
        if value == uncertain and value['retry_allowed'] is False:
            return {**uncertain, 'native_uncertain':True}
        if value.get('state')=='failed' and value.get('send_attempted') is False:
            return {'state':'failed','send_attempted':False,**_selection_diagnostic(value)}
        if value.get('state')=='sent' and value.get('verified') is True:
            delivery = value.get('delivery_status')
            return {'state':'sent','verified':True,
                    'delivery_status':delivery if delivery in ('delivered','read') else 'unknown'}
        return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}


class PersonalWhatsAppSender:
    def __init__(self, whatsapp=None, transport=None):
        self.wa=whatsapp or PersonalWhatsApp()
        self.transport=transport or NativeWhatsAppTransport(self.wa.connector.private_root)

    def _schema(self, con):
        con.execute('CREATE TABLE IF NOT EXISTS wa_sends (id TEXT PRIMARY KEY, draft TEXT UNIQUE NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL, result TEXT, created REAL NOT NULL)')

    @staticmethod
    def _view(row):
        receipt = json.loads(row['result'] or '{}')
        # Reconstruct only fixed, public error codes and messages. Never expose
        # native output or use a pre-send hint for an uncertain outcome.
        stage = receipt.get('stage')
        failure = {}
        if row['state']=='failed' and isinstance(stage, str) and stage in _ATTACHMENT_HINTS:
            failure = {'error':stage.upper(), 'message':_ATTACHMENT_HINTS[stage]}
        if row['state']=='unknown' and isinstance(stage,str) and stage in _UNCERTAIN_PHOTO_STAGES:
            failure = {'diagnostic':{'stage':stage}}
        delivery = receipt.get('delivery_status','unknown')
        if row['state'] != 'sent' or delivery not in ('delivered', 'read'):
            delivery = 'unknown'
        return {'operation_id':row['id'],'draft_id':row['draft'],'state':row['state'],
                'sent':True if row['state']=='sent' else None if row['state'] in {'sending','unknown'} else False,
                'send_verified':row['state']=='sent','delivery_status':delivery,
                'delivery_verified':delivery in ('delivered','read'),'read_verified':delivery=='read',
                'verification_pending':row['state']=='unknown' and 'pending_proof' in receipt,
                'retry_allowed':False, **failure}

    def status(self, operation_id):
        check_id(operation_id)
        if not self.wa.connector.database.exists():return {'recorded':False}
        with self.wa.connector._db() as con:
            if not con.execute("SELECT 1 FROM sqlite_master WHERE name='wa_sends'").fetchone():return {'recorded':False}
            row=con.execute('SELECT * FROM wa_sends WHERE id=?',(operation_id,)).fetchone()
            return {'recorded':True,**self._view(row)} if row else {'recorded':False}

    def status_for_draft(self, draft_id):
        check_id(draft_id)
        if not self.wa.connector.database.exists():return {'recorded':False}
        with self.wa.connector._db() as con:
            if not con.execute("SELECT 1 FROM sqlite_master WHERE name='wa_sends'").fetchone():return {'recorded':False}
            row=con.execute('SELECT * FROM wa_sends WHERE draft=?',(draft_id,)).fetchone()
            return {'recorded':True,**self._view(row)} if row else {'recorded':False}

    def check_self(self, data):
        if data != {'action':'wa_check_self','confirmed':True} or data.get('confirmed') is not True:
            raise ConnectorError('INVALID_ARGUMENTS','Kontrola vlastního chatu nemá příjemce ani obsah.')
        try:
            with exclusive_file_lock(self.wa.connector.private_root/'whatsapp-send',timeout=0):
                if not self.wa.connector.status()['enabled']:
                    policy.deny()
                return self.transport.check_self()
        except FileLockTimeoutError as exc:
            raise ConnectorError('BUSY','Počkej na dokončení odesílání.') from exc

    def confirm_send(self, data):
        if not isinstance(data,dict) or set(data)!={'request_id','confirmed','draft_id','digest'} or data.get('confirmed') is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED','Odeslání potvrď podle úplného náhledu přímo na Macu.')
        check_id(data['request_id']);check_id(data['draft_id'])
        if not isinstance(data['digest'],str) or len(data['digest'])!=64:
            raise ConnectorError('INVALID_ARGUMENTS','Neplatný otisk návrhu.')
        old=self.status(data['request_id'])
        if old.get('recorded'):
            with self.wa.connector._db() as con:
                row=con.execute('SELECT * FROM wa_sends WHERE id=?',(data['request_id'],)).fetchone()
                if row['draft']!=data['draft_id'] or row['digest']!=data['digest']:
                    raise ConnectorError('CONFLICT','Stejné ID už patří jiné zprávě.')
            return old
        try:
            with exclusive_file_lock(self.wa.connector.private_root/'whatsapp-send',timeout=0):
                return self._send_locked(data)
        except FileLockTimeoutError as exc:
            raise ConnectorError('BUSY','Jiné odesílání právě běží; nic se neopakuje.') from exc

    def dispatch(self, draft, request_id):
        # No client confirmation flag. The durable draft must carry a live, exact policy pin.
        check_id(request_id)
        try:
            with exclusive_file_lock(self.wa.connector.private_root/'whatsapp-send',timeout=0):
                return self._send_locked({'draft_id':draft['draft_id'], 'digest':draft['digest'],
                                          'request_id':request_id}, automatic=True)
        except FileLockTimeoutError as exc:
            raise ConnectorError('BUSY','Jiné odesílání už běží.') from exc

    def _send_locked(self, data, *, automatic=False):
        with self.wa._transaction() as (con,config):
            self._schema(con)
            prior=con.execute('SELECT * FROM wa_sends WHERE id=? OR draft=?',(data['request_id'],data['draft_id'])).fetchone()
            if prior:
                if prior['id']!=data['request_id'] or prior['digest']!=data['digest'] or prior['draft']!=data['draft_id']:
                    raise ConnectorError('ALREADY_SENT_OR_UNKNOWN','Původní odeslání už má účtenku. Znovu se nespustí.')
                return {'recorded':True,**self._view(prior)}
            row,body,_=self.wa._valid(con,config,data['draft_id'],data['digest'])
            if row['state']!='prepared':
                raise ConnectorError('ALREADY_HANDED_OFF','Návrh už byl předaný. Nejprve ověř původní výsledek.')
            items = body['attachments']
            if not items and not body['text'].strip():
                raise ConnectorError('INVALID_ARGUMENTS','Prázdnou zprávu nelze odeslat.')
            if automatic:
                pin = policy.authorize(config, body, automatic=True)
                if (not pin or pin != body.get('authorization') or not con.execute(
                        "SELECT 1 FROM wa_operations WHERE id=? AND kind='prepare' AND target=?",
                        (data['request_id'],row['id'])).fetchone()):
                    policy.deny()
                if con.execute("SELECT count(*) FROM wa_sends WHERE created>?",(self.wa.clock()-60,)).fetchone()[0] >= 5:
                    policy.deny('RATE_LIMIT')
            extra = policy.required(body['text'], items) - {'text','photo'}
            group = body['recipient'].get('kind') == 'group'
            if group:
                extra.add('group')
            if automatic:
                extra.add('autonomous')
            requirements = sorted(extra)
            version = None
            if hasattr(type(self.transport), 'require_ready'):
                version = self.transport.require_ready(text_only=not items,extra=requirements)
            elif hasattr(self.transport, 'available'):
                ready = (self.transport.available(text_only=not items,extra=requirements) if extra else
                         self.transport.available() if items else self.transport.available(text_only=True))
                if not ready:
                    raise ConnectorError('GUI_UNAVAILABLE','Adaptér, relace nebo ověření daného režimu není dostupné.')
            payload={'text':body['text'],'requirements':requirements,'automatic':automatic,
                     'expires_at':row['expires'],'request_id':data['request_id'],
                     'generation':config['generation'],'digest':row['digest']}
            if group:
                cid = body['recipient']['contact_id']
                # Empty means a verified group without a subject. Never pass
                # its local display alias to the adapter as a search term.
                payload['group'] = config['wa_send']['recipients'][cid]['group']['title']
                payload['group_id'] = config['wa_search'][cid]['jid']
            else:
                payload['phone'] = body['recipient']['phone']
            if items:
                if len({item['name'].casefold() for item in items}) != len(items):
                    raise ConnectorError('INVALID_ARGUMENTS','Přílohy musí mít odlišné názvy.')
                files = [self._spool(con,config,item,data['request_id'],index) for index,item in enumerate(items)]
                payload.update(files[0])
                payload['files'] = files
            pin = receipts.capture(config, body, version)
            if row['expires'] <= self.wa.clock():
                raise ConnectorError('EXPIRED','Platnost zprávy skončila.')
            # Committed before any GUI action. A killed process leaves sending,
            # which is an unknown effect, never permission to call again.
            con.execute('INSERT INTO wa_sends VALUES (?,?,?,?,?,?)',(data['request_id'],row['id'],row['digest'],'sending',encoded({'automatic':automatic}),self.wa.clock()))
            con.execute("UPDATE wa_drafts SET state='sending' WHERE id=?",(row['id'],))
        try:result=self.transport(payload)
        except Exception:result={'state':'unknown'}
        state = 'unknown'
        if isinstance(result, dict):
            if result.get('state') == 'sent' and result.get('verified') is True:
                state = 'sent'
            elif result.get('state') == 'failed' and result.get('send_attempted') is False:
                state = 'failed'
        ended = self.wa.clock()
        delivery = result.get('delivery_status') if state == 'sent' else None
        receipt = {'state': state, 'automatic': automatic,
                   'delivery_status': delivery if delivery in ('delivered','read') else 'unknown'}
        if state == 'failed':
            receipt.update(_selection_diagnostic(result))
        # A filename in a bubble is not an identity proof for an attachment.
        # A clipboard preview alone cannot cause a coincidental outgoing
        # message to be attributed to this operation.
        media_claim = bool(version and items and not group and state == 'sent')
        uncertain = state == 'unknown' and isinstance(result, dict) and result.get('native_uncertain') is True
        if (uncertain and items and isinstance(result.get('stage'),str)
                and result['stage'] in _UNCERTAIN_PHOTO_STAGES):
            receipt['stage'] = result['stage']
            if len(items)==1 and items[0]['kind']=='photo' and not group:
                pressed = result.get('photo_pressed_at')
                if (pin and result['stage']=='clipboard_send' and type(pressed) is float
                        and math.isfinite(pressed) and pressed<=ended):
                    pin = {**pin,'photo_pressed_at':pressed}
                else:
                    pin = None
        if media_claim:
            state = 'unknown'
            receipt.update(state=state, delivery_status='unknown')
        if media_claim or uncertain:
            receipt['proof'] = 'awaiting_history' if pin else 'no_history_snapshot'
        elif state == 'sent':
            receipt['proof'] = 'native_ui'
        if (media_claim or uncertain) and pin:
            receipt['pending_proof'] = {**pin, 'ended':ended,
                                        'ui_delivery': delivery if media_claim else None}
        with self.wa._transaction(enabled=False) as (con,config):
            if 'pending_proof' in receipt:
                marker = con.execute('SELECT * FROM wa_sends WHERE id=?', (data['request_id'],)).fetchone()
                receipt, _ = self._corroborate(con, config, marker, receipt, self.wa.clock())
                state = receipt['state']
            con.execute('UPDATE wa_sends SET state=?,result=? WHERE id=?',(state,encoded(receipt),data['request_id']))
            con.execute('UPDATE wa_drafts SET state=? WHERE id=?',(state,data['draft_id']))
            row=con.execute('SELECT * FROM wa_sends WHERE id=?',(data['request_id'],)).fetchone()
            return {'recorded':True,**self._view(row)}

    def _corroborate(self, con, config, row, receipt, now):
        """Return (receipt, wait for a later read). Never invoke a transport."""
        pin = receipt.get('pending_proof')
        if not pin or receipt.get('state') != 'unknown':
            return receipt, False
        end = pin['ended']
        wait = end <= now < end + receipts.RECHECK_SECONDS
        draft = con.execute('SELECT * FROM wa_drafts WHERE id=?', (row['draft'],)).fetchone()
        if (not wait or not draft or draft['digest'] != row['digest'] or not config['enabled']
                or draft['generation'] != config['generation'] or draft['state'] != row['state']):
            return receipt, False
        try:
            body = json.loads(draft['body'])
            if (fingerprint(body) != row['digest']
                    or policy.recipient(con, config, body['recipient']['contact_id']) != body['recipient']
                    or (receipt['automatic'] and (not body.get('authorization') or
                        policy.authorize(config, body, automatic=True) != body['authorization']))):
                return receipt, False
        except (ConnectorError, KeyError, TypeError, ValueError):
            return receipt, False
        def original(item):
            _, _, data = self.wa.connector._verified_reference(con, config, item['file_id'], include_bytes=True)
            return data

        if not receipts.verify(config, body, pin, row['created'], end, now, original=original):
            return receipt, wait
        delivery = pin.get('ui_delivery')
        return {'state':'sent', 'automatic':receipt['automatic'], 'proof':'direct_history',
                'delivery_status':delivery if delivery in ('delivered','read') else 'unknown'}, False

    def recheck_unknown(self, draft_id, operation_id):
        """Reconcile a delayed local acknowledgement, without reopening the request."""
        check_id(draft_id)
        check_id(operation_id)
        with self.wa._transaction(enabled=False, schema=False) as (con, config):
            row = con.execute('SELECT * FROM wa_sends WHERE draft=? AND id=?',
                              (draft_id, operation_id)).fetchone()
            if not row or row['state'] != 'unknown':
                return False
            receipt, waiting = self._corroborate(con, config, row, json.loads(row['result']), self.wa.clock())
            if receipt['state'] == 'sent':
                con.execute("UPDATE wa_sends SET state='sent',result=? WHERE id=? AND state='unknown'",
                            (encoded(receipt), operation_id))
                con.execute("UPDATE wa_drafts SET state='sent' WHERE id=? AND state='unknown'", (draft_id,))
            elif not waiting and receipt.pop('pending_proof', None):
                receipt['proof'] = 'history_unconfirmed'
                con.execute("UPDATE wa_sends SET result=? WHERE id=? AND state='unknown'",
                            (encoded(receipt), operation_id))
            return waiting

    def _spool(self, con, config, item, request_id, index):
        # Revalidated bytes are copied into a private, immutable send spool.
        actual,_,raw=self.wa.connector._verified_reference(con,config,item['file_id'],include_bytes=True)
        if actual['sha256']!=item['sha256']:
            raise ConnectorError('FILE_CHANGED','Fotografie se změnila.')
        spool=self.wa.connector.private_root/'send-spool'
        if spool.is_symlink():raise ConnectorError('FORBIDDEN','Neplatný adresář příloh.')
        spool.mkdir(exist_ok=True,mode=0o700)
        folder=spool/request_id
        if index == 0:
            folder.mkdir(exist_ok=False,mode=0o700)
        if folder.is_symlink() or folder.resolve().parent != spool.resolve():
            policy.deny()
        filename=Path(item['name']).name
        if filename!=item['name'] or not filename or '\x00' in filename:
            raise ConnectorError('INVALID_ARGUMENTS','Neplatný název fotografie.')
        path=folder/filename
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(fd,'wb') as target:
            if actual['directory'] == 'chatgpt':
                from app.personal_connector_import import track_copy
                track_copy(self.wa.connector, item['file_id'], request_id, os.fstat(fd).st_ino)
            target.write(raw)
            target.flush()
            os.fsync(target.fileno())
        return {'file': str(path.resolve()), 'sha256': item['sha256']}
