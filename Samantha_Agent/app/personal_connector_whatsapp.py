"""Private WhatsApp preparation and explicit manual handoff, never a sender.

No network, shell, AppleScript, UI scraping or account token access. Contact
pairing and handoff grants are exposed only by the trusted loopback Cockpit.
The model may find a paired contact and prepare a draft; it cannot confirm it.
"""
from contextlib import contextmanager
import hashlib
import hmac
import json
from pathlib import Path
import re
import secrets
import unicodedata

from app.personal_connector import PersonalConnector, ConnectorError, REFERENCE_TTL
from app import personal_connector_policy as policy

ID = re.compile(r'^[A-Za-z0-9_-]{8,128}$')
PHONE = re.compile(r'^\+[1-9][0-9]{6,14}$')
RETENTION = 7 * 86400
MAX_ATTACHMENTS = 10
MAX_TOTAL_BYTES = 50 * 1024 * 1024


def encoded(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def fingerprint(value):
    return hashlib.sha256(encoded(value).encode()).hexdigest()


def check_id(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ConnectorError('INVALID_ARGUMENTS', 'Neplatné ID požadavku nebo návrhu.')
    return value


def name(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 100 or any(ord(c) < 32 for c in value):
        raise ConnectorError('INVALID_ARGUMENTS', 'Vyplň jednoznačné jméno kontaktu.')
    return unicodedata.normalize('NFC', value.strip())


class PersonalWhatsApp:
    def __init__(self, connector=None):
        self.connector = connector or PersonalConnector()
        self.clock = self.connector.clock

    @contextmanager
    def _transaction(self, *, enabled=True, schema=True):
        if not self.connector.database.exists():
            raise ConnectorError('FORBIDDEN', 'Nejprve nastav a zapni konektor.')
        with self.connector._db(write=True) as connection:
            config = self.connector._config(connection)
            if enabled and not config['enabled']:
                raise ConnectorError('FORBIDDEN', 'Konektor je vypnutý.')
            if not schema:
                if not connection.execute("SELECT 1 FROM sqlite_master WHERE name='wa_drafts'").fetchone():
                    raise ConnectorError('NOT_FOUND', 'Návrh neexistuje.')
            else:
                connection.execute('CREATE TABLE IF NOT EXISTS wa_contacts (id TEXT PRIMARY KEY, alias_key TEXT, body TEXT NOT NULL, revision TEXT NOT NULL, active INTEGER NOT NULL, UNIQUE(alias_key, body))')
                connection.execute('CREATE TABLE IF NOT EXISTS wa_drafts (id TEXT PRIMARY KEY, body TEXT NOT NULL, digest TEXT NOT NULL, generation TEXT NOT NULL, expires REAL NOT NULL, created REAL NOT NULL, state TEXT NOT NULL)')
                connection.execute('CREATE TABLE IF NOT EXISTS wa_operations (id TEXT PRIMARY KEY, kind TEXT NOT NULL, fingerprint TEXT NOT NULL, target TEXT NOT NULL, created REAL NOT NULL)')
                connection.execute('CREATE TABLE IF NOT EXISTS wa_grants (draft TEXT PRIMARY KEY, operation TEXT NOT NULL, token TEXT NOT NULL)')
                # Keep metadata tombstones for idempotency; discard old private text
                # opportunistically. No source file or contact is removed.
                connection.execute("UPDATE wa_drafts SET body='{}', state='expired' WHERE created < ? AND body != '{}'", (self.clock() - RETENTION,))
            yield connection, config

    def state(self):
        status = self.connector.status()
        contacts, searchable, groups, media = [], [], [], []
        permissions = policy.view({})
        if self.connector.database.exists() and status['enabled']:
            with self.connector._db() as connection:
                exists = connection.execute("SELECT 1 FROM sqlite_master WHERE name='wa_contacts'").fetchone()
                config = self.connector._config(connection)
                permissions = policy.view(config)
                grants = config.get("wa_search", {})
                media = [cid for cid, grant in grants.items() if grant.get("media_nonce")]
                groups = [{"group_id": gid, "alias": g["alias"]} for gid, g in grants.items()
                          if g.get("kind") == "group"]
                if exists:
                    for row in connection.execute('SELECT * FROM wa_contacts WHERE active=1 ORDER BY alias_key,id'):
                        value = json.loads(row['body'])
                        contacts.append(self._contact_view(row['id'], value))
                        if grants.get(row['id'], {}).get('revision') == row['revision']:
                            searchable.append(row['id'])
        return {'send_policy': permissions, 'mode': status['whatsapp_mode'], 'prepare_available': status['enabled'],
                'search_contacts': searchable, 'search_groups': groups, 'media_search': media,
                'automatic_sending': permissions['enabled'], 'delivery_verified': False, 'cloud_connected': status['cloud_connected'],
                'app_installed': (Path('/Applications/WhatsApp.app').is_dir() or (Path.home() / 'Applications/WhatsApp.app').is_dir()),
                'login_status': 'not_checked', 'contacts': contacts}

    def pending_drafts(self):
        if not self.connector.database.exists() or not self.connector.status()['enabled']:return []
        with self.connector._db() as con:
            if not con.execute("SELECT 1 FROM sqlite_master WHERE name='wa_drafts'").fetchone():return []
            config=self.connector._config(con)
            rows = con.execute("SELECT * FROM wa_drafts WHERE state='prepared' AND expires>? ORDER BY created DESC", (self.clock(),))
            pending = []
            for row in rows:
                item = self._summary(row, config)
                if item['state'] == 'prepared' and not item.get('preauthorized'):
                    pending.append(item)
                    if len(pending) == 20:
                        break
            return pending

    @staticmethod
    def _contact_view(contact_id, body):
        if body.get('kind') == 'group':
            return {'contact_id':contact_id,'alias':body['alias'],'kind':'group',
                    'display_name':body['display_name'],'members':body['members'],'phone_hint':'skupina'}
        return {'contact_id': contact_id, 'alias': body['alias'], 'display_name': body['display_name'],
                'phone_hint': '…' + body['phone'][-4:]}

    @staticmethod
    def _operation(connection, request_id, kind, value):
        check_id(request_id)
        row = connection.execute('SELECT * FROM wa_operations WHERE id=?', (request_id,)).fetchone()
        if row and (row['kind'] != kind or row['fingerprint'] != fingerprint(value)):
            raise ConnectorError('CONFLICT', 'Stejné ID už patří jinému požadavku.')
        return row

    def _record(self, connection, request_id, kind, value, target):
        connection.execute('INSERT INTO wa_operations VALUES (?,?,?,?,?)', (request_id, kind, fingerprint(value), target, self.clock()))

    def pair_contact(self, payload):
        if not isinstance(payload, dict) or set(payload) != {'request_id','confirmed','alias','display_name','phone'} or payload['confirmed'] is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED', 'Kontakt potvrď v místním ovládání konektoru.')
        body = {'alias': name(payload['alias']), 'display_name': name(payload['display_name']), 'phone': payload['phone']}
        if not isinstance(body['phone'], str) or not PHONE.fullmatch(body['phone']):
            raise ConnectorError('INVALID_ARGUMENTS', 'Zadej číslo s mezinárodní předvolbou, například +420…; bez mezer.')
        with self._transaction() as (connection, config):
            if any(g.get("kind") == "group" and g["alias"].casefold() == body["alias"].casefold()
                   for g in config.get("wa_search", {}).values()):
                raise ConnectorError("INVALID_ARGUMENTS", "Název už používá povolená skupina.")
            previous = self._operation(connection, payload['request_id'], 'pair', body)
            if previous:
                row = connection.execute('SELECT * FROM wa_contacts WHERE id=?', (previous['target'],)).fetchone()
            else:
                row = connection.execute('SELECT * FROM wa_contacts WHERE alias_key=? AND body=?', (body['alias'].casefold(), encoded(body))).fetchone()
                if row is None:
                    if connection.execute('SELECT count(*) FROM wa_contacts').fetchone()[0] >= 128:
                        raise ConnectorError('RESOURCE_LIMIT', 'Seznam kontaktů je plný.')
                    contact_id = secrets.token_urlsafe(24)
                    connection.execute('INSERT INTO wa_contacts VALUES (?,?,?,?,1)', (contact_id,body['alias'].casefold(),encoded(body),secrets.token_urlsafe(24)))
                    row = connection.execute('SELECT * FROM wa_contacts WHERE id=?', (contact_id,)).fetchone()
                if not row['active']:
                    connection.execute('UPDATE wa_contacts SET active=1, revision=? WHERE id=?', (secrets.token_urlsafe(24), row['id']))
                self._record(connection, payload['request_id'], 'pair', body, row['id'])
            return self._contact_view(row['id'], json.loads(row['body']))

    def deactivate_contact(self, payload):
        if not isinstance(payload, dict) or set(payload) != {'request_id','confirmed','contact_id'} or payload['confirmed'] is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED', 'Vypnutí kontaktu potvrď v místním ovládání.')
        check_id(payload['contact_id'])
        with self._transaction(enabled=False) as (connection, config):
            value = {'contact_id': payload['contact_id']}
            previous = self._operation(connection, payload['request_id'], 'unpair', value)
            row = connection.execute('SELECT id FROM wa_contacts WHERE id=?', (payload['contact_id'],)).fetchone()
            if not row:
                raise ConnectorError('CONTACT_NOT_FOUND', 'Kontakt neexistuje.')
            if not previous:
                connection.execute('UPDATE wa_contacts SET active=0, revision=? WHERE id=?', (secrets.token_urlsafe(24), row['id']))
                removed = config.get('wa_send', {}).get('recipients', {}).pop(row['id'], None)
                if config.get("wa_search", {}).pop(row["id"], None) or removed:
                    connection.execute("UPDATE config SET body=? WHERE singleton=1", (encoded(config),))
                self._record(connection, payload['request_id'], 'unpair', value, row['id'])
            return {'contact_id': row['id'], 'active': False, 'sent': None, 'sent_by_connector': False, 'delivery_state': 'not_observed'}

    def find_contact(self, alias):
        alias = name(alias).casefold()
        state = self.state()
        if not state['prepare_available']:
            raise ConnectorError('FORBIDDEN', 'Konektor je vypnutý.')
        matches = [contact for contact in state['contacts'] if contact['alias'].casefold() == alias]
        matches.extend({'contact_id': group['group_id']} for group in state['search_groups']
                       if group['alias'].casefold()==alias and group['group_id'] in state['send_policy']['recipients'])
        if len(matches) != 1:
            raise ConnectorError('AMBIGUOUS_CONTACT' if matches else 'CONTACT_NOT_FOUND', 'Vyber jednoznačný ručně spárovaný kontakt v Cockpitu.')
        return matches[0]

    def prepare(self, contact_id, text, file_ids, request_id, *, send_now=False, issued=None,
                deadline=None, photos_only=False):
        check_id(contact_id); check_id(request_id)
        if (not isinstance(text, str) or len(text) > 4096 or '\x00' in text or
                not isinstance(file_ids, list) or len(file_ids) > MAX_ATTACHMENTS or
                any(not isinstance(item, str) for item in file_ids) or len(set(file_ids)) != len(file_ids) or
                (not text.strip() and not file_ids)):
            raise ConnectorError('INVALID_ARGUMENTS', 'Návrh musí mít text do 4096 znaků nebo nejvýše 10 různých příloh.')
        value = {'contact_id': contact_id, 'text': text, 'file_ids': file_ids}
        if send_now:
            value['intent'] = 'send_now'
        with self._transaction() as (connection, config):
            previous = self._operation(connection, request_id, 'prepare', value)
            if previous:
                result = self._summary(self._row(connection, previous['target']), config)
                if result.get('preauthorized'):
                    result['recovered'] = True
                return result
            if connection.execute("SELECT count(*) FROM wa_operations WHERE kind='prepare' AND created>?", (self.clock()-3600,)).fetchone()[0] >= 30:
                raise ConnectorError('RESOURCE_LIMIT', 'Za hodinu lze připravit nejvýše 30 návrhů.')
            recipient = policy.recipient(connection, config, contact_id)
            attachments = []
            expires = self.clock() + REFERENCE_TTL
            if deadline is not None:
                expires = min(expires, deadline)
            for file_id in file_ids:
                actual, validity, _ = self.connector._verified_reference(connection, config, file_id)
                if actual['directory'] == 'chatgpt':
                    from app.personal_connector_import import consume
                    consume(connection, file_id, actual['binding'], contact_id)
                if photos_only and actual.get('kind', 'photo') != 'photo':
                    raise ConnectorError('INVALID_ARGUMENTS','photo_ids smí obsahovat jen fotografie.')
                attachments.append({'file_id': file_id, 'kind': actual.get('kind','photo'), 'name': actual['name'], 'directory': actual['directory'],
                                    'size_bytes': actual['identity'][2], 'sha256': actual['sha256']})
                expires = min(expires, validity)
            if sum(item['size_bytes'] for item in attachments) > MAX_TOTAL_BYTES:
                raise ConnectorError('RESOURCE_LIMIT', 'Přílohy dohromady přesahují 50 MiB.')
            if self.clock() >= expires:
                raise ConnectorError('EXPIRED', 'Výběr fotografií vypršel; připrav nový.')
            body = {'recipient': recipient, 'text': text, 'attachments': attachments}
            body['file_grants'] = {item['directory']:config['wa_send']['directories'][item['directory']]['epoch']
                                   for item in attachments if item.get('kind') in ('video','document') or item['directory']=='chatgpt'}
            if send_now:
                pin = policy.authorize(config, body, automatic=True, issued=issued)
                if pin:
                    body['authorization'] = pin
            if any(item['directory'] == 'downloads' for item in attachments):
                body['downloads_generation'] = config['downloads']['generation']
            draft_id = secrets.token_urlsafe(24)
            connection.execute('INSERT INTO wa_drafts VALUES (?,?,?,?,?,?,?)', (draft_id,encoded(body),fingerprint(body),config['generation'],expires,self.clock(),'prepared'))
            self._record(connection, request_id, 'prepare', value, draft_id)
            return self._summary(self._row(connection, draft_id), config)

    @staticmethod
    def _row(connection, draft_id):
        check_id(draft_id)
        row = connection.execute('SELECT * FROM wa_drafts WHERE id=?', (draft_id,)).fetchone()
        if not row:
            raise ConnectorError('NOT_FOUND', 'Návrh neexistuje.')
        return row

    def _summary(self, row, config):
        state = row['state']
        if state in {'prepared','manual_handoff'}:
            if row['expires'] <= self.clock():state = 'expired'
            elif not config['enabled'] or row['generation'] != config['generation']:state = 'revoked'
        body = json.loads(row['body'])
        if ('downloads_generation' in body and state in {'prepared', 'manual_handoff'}
                and body['downloads_generation'] != config.get('downloads', {}).get('generation')):
            state = 'revoked'
        visible = state in {'prepared', 'manual_handoff'}
        return {'draft_id': row['id'], 'digest': row['digest'], 'state': state,
                'expires_at': row['expires'], 'automatic_sending': False, 'sent': None, 'sent_by_connector': False, 'delivery_state': 'not_observed',
                'recipient': self._contact_view(body['recipient']['contact_id'],body['recipient']) if visible else None,
                'attachments': body.get('attachments', []) if visible else [], 'verification_required': True,
                **({'preauthorized': True} if body.get('authorization') else {})}

    def _valid(self, connection, config, draft_id, digest=None):
        row = self._row(connection, draft_id)
        summary = self._summary(row, config)
        if summary['state'] not in {'prepared', 'manual_handoff'}:
            raise ConnectorError('EXPIRED' if summary['state']=='expired' else 'FORBIDDEN', 'Návrh už není platný; vytvoř nový.')
        body = json.loads(row['body'])
        if fingerprint(body) != row['digest'] or (digest is not None and not hmac.compare_digest(str(digest), row['digest'])):
            raise ConnectorError('CONFLICT', 'Návrh neodpovídá zobrazenému otisku.')
        try:
            contact = policy.recipient(connection, config, body['recipient']['contact_id'])
        except ConnectorError as exc:
            if exc.code != 'CONTACT_NOT_FOUND':
                raise
            raise ConnectorError('CONTACT_CHANGED','Kontakt byl vyřazen.') from None
        if contact != body['recipient']:
            raise ConnectorError('CONTACT_CHANGED', 'Kontakt se změnil; připrav nový návrh.')
        for item in body['attachments']:
            actual, _, _ = self.connector._verified_reference(connection, config, item['file_id'])
            if actual['sha256'] != item['sha256'] or actual['directory'] != item.get('directory', 'documents'):
                raise ConnectorError('FILE_CHANGED', 'Příloha se změnila; připrav nový návrh.')
        if self.clock() >= row['expires']:
            raise ConnectorError('EXPIRED', 'Platnost návrhu právě skončila.')
        return row, body, summary

    def preview(self, draft_id):
        with self._transaction(schema=False) as (connection, config):
            _, body, summary = self._valid(connection, config, draft_id)
            return {**summary,'recipient':body['recipient'],'text':body['text'],'attachment_count':len(body['attachments']),
                    'instruction':'Návrh nic neodesílá. Před ručním odesláním zkontroluj chat, text a všechny přílohy ve WhatsAppu.'}

    def confirm(self, payload):
        if not isinstance(payload,dict) or set(payload)!={'request_id','confirmed','draft_id','digest'} or payload['confirmed'] is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED', 'Předání potvrď podle úplného náhledu v místním Cockpitu.')
        check_id(payload['request_id'])
        value = {'draft_id':payload['draft_id'],'digest':payload['digest']}
        with self._transaction() as (connection, config):
            row, body, _ = self._valid(connection, config, payload['draft_id'],payload['digest'])
            if body['recipient'].get('kind') == 'group':
                raise ConnectorError('FORBIDDEN','Skupinu nelze otevřít odkazem na telefonní číslo.')
            previous = self._operation(connection,payload['request_id'],'confirm',value)
            if row['state']=='manual_handoff' and not previous:
                raise ConnectorError('ALREADY_HANDED_OFF','Návrh už byl předaný. Ověř původní operaci, nepřipravuj druhé předání.')
            if not previous:
                token=secrets.token_urlsafe(32)
                connection.execute('INSERT INTO wa_grants VALUES (?,?,?)',(row['id'],payload['request_id'],token))
                connection.execute("UPDATE wa_drafts SET state='manual_handoff' WHERE id=?",(row['id'],))
                self._record(connection,payload['request_id'],'confirm',value,row['id'])
            grant=connection.execute('SELECT * FROM wa_grants WHERE draft=?',(row['id'],)).fetchone()
            return {'draft_id':row['id'],'state':'manual_handoff','grant':grant['token'],
                    'chat_url':'https://wa.me/'+body['recipient']['phone'][1:],
                    'expires_at':row['expires'],'sent':None,'sent_by_connector':False,'delivery_state':'not_observed','automatic_sending':False}

    def preview_photo(self, payload):
        if (not isinstance(payload,dict) or set(payload)!={'draft_id','digest','index'}
                or type(payload['index']) is not int):
            raise ConnectorError('INVALID_ARGUMENTS','Neplatný náhled přílohy.')
        with self._transaction(schema=False) as (connection,config):
            _,body,_=self._valid(connection,config,payload['draft_id'],payload['digest'])
            if not 0<=payload['index']<len(body['attachments']):
                raise ConnectorError('INVALID_ARGUMENTS','Příloha neexistuje.')
            item=body['attachments'][payload['index']]
            if item.get('kind','photo') != 'photo':
                raise ConnectorError('INVALID_ARGUMENTS','Tato příloha není fotografie.')
            actual,_,raw=self.connector._verified_reference(connection,config,item['file_id'],include_bytes=True)
            if actual['sha256']!=item['sha256']:
                raise ConnectorError('FILE_CHANGED','Příloha se změnila.')
            from app.personal_connector_actions import photo_preview
            return photo_preview(raw)

    def attachment(self, payload):
        if (not isinstance(payload,dict) or set(payload)!={'draft_id','grant','index'} or
                type(payload['index']) is not int or not isinstance(payload['grant'],str) or not 40<=len(payload['grant'])<=64):
            raise ConnectorError('INVALID_ARGUMENTS','Neplatný požadavek na přílohu.')
        with self._transaction(schema=False) as (connection,config):
            row,body,_=self._valid(connection,config,payload['draft_id'])
            grant=connection.execute('SELECT * FROM wa_grants WHERE draft=?',(row['id'],)).fetchone()
            if row['state']!='manual_handoff' or not grant or not hmac.compare_digest(grant['token'],payload['grant']):
                raise ConnectorError('CONFIRMATION_REQUIRED','Příloha vyžaduje potvrzený místní náhled.')
            if not 0<=payload['index']<len(body['attachments']):
                raise ConnectorError('INVALID_ARGUMENTS','Příloha neexistuje.')
            item=body['attachments'][payload['index']]
            actual,_,data=self.connector._verified_reference(connection,config,item['file_id'],include_bytes=True)
            if actual['sha256']!=item['sha256'] or self.clock()>=row['expires']:
                raise ConnectorError('FILE_CHANGED','Přílohu nelze potvrdit; připrav nový návrh.')
            return item['name'],data

    def cancel(self,payload):
        if not isinstance(payload,dict) or set(payload)!={'request_id','confirmed','draft_id'} or payload['confirmed'] is not True:
            raise ConnectorError('CONFIRMATION_REQUIRED','Zrušení návrhu potvrď v místním ovládání.')
        check_id(payload['request_id'])
        with self._transaction(enabled=False) as (connection,config):
            row=self._row(connection,payload['draft_id'])
            previous=self._operation(connection,payload['request_id'],'cancel',{'draft_id':row['id']})
            if not previous:
                if row['state'] not in {'prepared','manual_handoff'}:
                    raise ConnectorError('CONFLICT','Probíhající nebo ukončenou operaci už nelze zrušit.')
                connection.execute("UPDATE wa_drafts SET state='cancelled' WHERE id=?",(row['id'],))
                self._record(connection,payload['request_id'],'cancel',{'draft_id':row['id']},row['id'])
            return self._summary(self._row(connection,row['id']),config)

    def _draft_status(self, connection, draft):
        state = self._summary(draft, self.connector._config(connection))['state']
        if state == 'prepared':
            recipient = json.loads(draft['body'])['recipient']
            try:
                current = policy.recipient(connection, self.connector._config(connection), recipient['contact_id'])
            except ConnectorError:
                return 'revoked'
            if current != recipient:
                return 'revoked'
        return state

    def operation_status(self,request_id):
        check_id(request_id)
        if not self.connector.database.exists():
            raise ConnectorError('NOT_FOUND','Původní operace neexistuje.')
        with self.connector._db() as connection:
            exists=connection.execute("SELECT 1 FROM sqlite_master WHERE name='wa_operations'").fetchone()
            row=connection.execute('SELECT * FROM wa_operations WHERE id=?',(request_id,)).fetchone() if exists else None
            if not row:raise ConnectorError('NOT_FOUND','Původní operace neexistuje; nic se neopakovalo.')
            result = {'request_id':request_id,'kind':row['kind'],'target_id':row['target'],
                      'state':'recorded','sent':None,'sent_by_connector':False,'delivery_state':'not_observed','automatic_sending':False}
            if row['kind'] == 'prepare':
                # The SDK knows the original request, not the later local confirmation ID.
                # Preserve the preparation receipt and report delivery separately.
                draft = self._row(connection, row['target'])
                state = self._draft_status(connection, draft)
                if connection.execute("SELECT 1 FROM sqlite_master WHERE name='wa_sends'").fetchone():
                    send = connection.execute('SELECT state,result FROM wa_sends WHERE draft=?',(row['target'],)).fetchone()
                    if send:
                        state = send['state']
                        receipt = json.loads(send['result'] or '{}')
                        delivery = receipt.get('delivery_status','unknown')
                        if state != 'sent' or delivery not in ('delivered','read'):
                            delivery = 'unknown'
                        result.update(send_verified=state=='sent', delivery_status=delivery,
                                      verification_pending=state=='unknown' and 'pending_proof' in receipt,
                                      delivery_verified=delivery in ('delivered','read'), read_verified=delivery=='read')
                result.update(operation_id=request_id, retry_allowed=False)
                if state != 'manual_handoff':
                    result.update(delivery_state={'prepared':'awaiting_confirmation','sending':'running',
                                                  'cancelled':'cancelled','revoked':'failed'}.get(state,state),
                                  sent=None if state in {'sending','unknown'} else state=='sent',
                                  sent_by_connector=state=='sent')
            return result
