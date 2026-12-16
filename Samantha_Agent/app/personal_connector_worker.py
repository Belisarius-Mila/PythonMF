"""Outbound-only private relay worker; deterministic tools, no second AI agent.

No listener or service installation. Only policy-pinned drafts may dispatch. Stable local receipts
separate a lost cloud reply from permission to perform an operation again.
"""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import subprocess
import time
from app.personal_connector import (
    DIRECTORY_CHANGED_MESSAGE, DOWNLOADS_CHANGED_MESSAGE, DOWNLOADS_DISABLED_MESSAGE,
    PersonalConnector, ConnectorError,
)
from app.personal_connector_import import ImportChannel, cleanup
from app.personal_connector_actions import PersonalConnectorActions
from app.personal_connector_send import PersonalWhatsAppSender
from app.file_persistence import exclusive_file_lock, FileLockTimeoutError

PRIVATE_READS = frozenset({'search_whatsapp', 'search_whatsapp_media', 'preview_whatsapp_media'})
SITE='https://samantha-personal-connector.fairfly9.chatgpt.site'
KEYCHAIN_SERVICE='cz.samantha.personal-connector'
KEYCHAIN_ACCOUNT='macbook-relay-v1'


class RelayCredentials:
    def __init__(self,runner=subprocess.run):self.runner=runner

    def load(self):
        value=self.runner(['/usr/bin/security','find-generic-password','-s',KEYCHAIN_SERVICE,'-a',KEYCHAIN_ACCOUNT,'-w'],capture_output=True,text=True,timeout=10,check=False)
        if value.returncode:raise ConnectorError('NOT_PAIRED','Nejprve spáruj Mac se soukromým pluginem.')
        try:result=json.loads(base64.urlsafe_b64decode(value.stdout.strip()))
        except Exception as exc:raise ConnectorError('NOT_PAIRED','Uložené připojení nelze načíst.') from exc
        if not isinstance(result,dict) or set(result)!={'site_token','agent_id','agent_secret'} or any(not isinstance(v,str) or not re.fullmatch(r'[A-Za-z0-9_-]{16,256}',v) for v in result.values()):
            raise ConnectorError('NOT_PAIRED','Neplatné připojení v Klíčence.')
        return result

    def save(self,value):
        # The value goes only through security's stdin, never argv/env/files/logs.
        encoded=base64.urlsafe_b64encode(json.dumps(value,separators=(',',':')).encode()).decode()
        result=self.runner(['/usr/bin/security','-i'],input=f'add-generic-password -U -s {KEYCHAIN_SERVICE} -a {KEYCHAIN_ACCOUNT} -w {encoded}\n',text=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=15,check=False)
        if result.returncode:raise ConnectorError('KEYCHAIN_UNAVAILABLE','Připojení se nepodařilo bezpečně uložit.')


class RelayClient:
    def __init__(self,credentials,*,client=None):
        import httpx
        self.credentials=credentials
        self.client=client or httpx.Client(timeout=15,follow_redirects=False,trust_env=False)

    def call(self,path,data):
        if path not in {'pair/start','pair/status','heartbeat','claim','result','receipt','send-status'}:
            raise ConnectorError('FORBIDDEN','Nepovolená cesta relay.')
        headers={'OAI-Sites-Authorization':'Bearer '+self.credentials['site_token'],
                 'X-Samantha-Agent':self.credentials['agent_id'],'Authorization':'Bearer '+self.credentials['agent_secret']}
        try:
            with self.client.stream('POST',SITE+'/v1/personal-connector/'+path,json=data,headers=headers) as response:
                raw=b''
                for chunk in response.iter_bytes():
                    raw+=chunk
                    if len(raw)>140000:raise ConnectorError('RESOURCE_LIMIT','Příliš velká odpověď relay.')
                if response.status_code!=200:raise ConnectorError('RELAY_UNAVAILABLE','Relay požadavek nepotvrdil. Nepřipravuj náhradní odeslání.')
                value=json.loads(raw)
                if not isinstance(value,dict):raise ValueError()
                return value
        except ConnectorError:raise
        except Exception as exc:raise ConnectorError('RELAY_UNAVAILABLE','Spojení relay není potvrzené; původní operace se neopakuje.') from exc


class ConnectorWorker:
    def __init__(self,client,connector=None):
        self.client=client;self.connector=connector or PersonalConnector()
        self.actions=PersonalConnectorActions(self.connector)
        self.import_channel = ImportChannel()
        self.import_protocol = False
        self.blob_verifier = False

    def _schema(self,con):
        con.execute('CREATE TABLE IF NOT EXISTS pc_worker_receipts (job TEXT PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL, result TEXT, draft TEXT, expires REAL NOT NULL)')

    def _cached(self,job):
        digest=hashlib.sha256(json.dumps({'kind':job['kind'],'args':job['args']},sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        with self.connector._db(write=True) as con:
            self._schema(con)
            row=con.execute('SELECT * FROM pc_worker_receipts WHERE job=?',(job['id'],)).fetchone()
            if row:
                if row['digest']!=digest:raise ConnectorError('CONFLICT','Stejné ID relay má jiný obsah.')
                return json.loads(row['result']) if row['result'] else {'state':'unknown','error':'UNKNOWN_OPERATION_STATE'}
            # Persist the original request key before invoking the sender. A post-crash
            # heartbeat may read its receipt, but must never execute the same job.
            original = job['args'].get('request_id') if job['kind']=='send_whatsapp' else None
            if not isinstance(original,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',original):
                original = None
            con.execute('INSERT INTO pc_worker_receipts VALUES (?,?,?,?,?,?)',
                        (job['id'],digest,'executing',None,original,job['expires_at']))
        try:
            if job['kind'] == 'import_chatgpt_file':
                result = self.import_channel.receive(self.actions.whatsapp, job)
            elif job['kind']=='send_whatsapp':
                # The authenticated relay assigns a five-minute send TTL. A
                # permission granted after enqueue must not upgrade a queued draft.
                result=self.actions.execute(job['kind'],job['args'],deadline=job['expires_at'],
                                            issued=job['expires_at']-300)
            else:
                result=self.actions.execute(job['kind'],job['args'])
        except ConnectorError as exc:
            result = {'state': 'expired' if exc.code=='EXPIRED' and job['kind'] in ('send_whatsapp', 'import_chatgpt_file') else 'failed',
                      'error': exc.code}
            if job['kind'] in PRIVATE_READS and exc.code in (
                    'SEARCH_DISABLED', 'SEARCH_SCOPE_UNVERIFIED', 'HISTORY_UNAVAILABLE', 'INVALID_ARGUMENTS',
                    'MEDIA_DISABLED', 'MEDIA_CHANGED', 'PREVIEW_UNAVAILABLE', 'RESOURCE_LIMIT'):
                result['message'] = str(exc)
            elif exc.code == 'DIRECTORY_CHANGED':
                result['message'] = DOWNLOADS_CHANGED_MESSAGE if str(exc) == DOWNLOADS_CHANGED_MESSAGE else DIRECTORY_CHANGED_MESSAGE
            elif exc.code == 'DOWNLOADS_DISABLED':
                result['message'] = DOWNLOADS_DISABLED_MESSAGE
        except Exception:result={'state':'unknown','error':'UNKNOWN_OPERATION_STATE'}
        with self.connector._db(write=True) as con:
            # Keep only a replay tombstone for searches, never the chat text.
            stored = None if job['kind'] in PRIVATE_READS else json.dumps(result,ensure_ascii=False)
            con.execute('UPDATE pc_worker_receipts SET state=?,result=?,draft=? WHERE job=?',(result['state'],stored,result.get('draft_id'),job['id']))
        return result

    def once(self, *, heartbeat=True):
        if heartbeat:
            cleanup(self.connector)
        if not self.connector.status()['enabled']:
            raise ConnectorError('FORBIDDEN','Konektor je vypnutý; worker nečte složku ani frontu.')
        try:
            with exclusive_file_lock(self.connector.private_root/'relay-worker',timeout=0):
                if heartbeat:
                    self._heartbeat()
                return self._claim()
        except FileLockTimeoutError as exc:raise ConnectorError('BUSY','Relay worker už běží.') from exc

    def _heartbeat(self):
        with self.connector._db() as con:
            config = self.connector._config(con)
        negotiating = not self.import_protocol
        if negotiating:
            reply = self.client.call('heartbeat', {})
            self.import_protocol = isinstance(reply, dict) and reply.get('import_protocol') == 1
            self.blob_verifier = self.import_protocol and reply.get('blob_verifier') == 1
        advertised = self.import_channel.advertise(config) if self.import_protocol else {}
        if advertised or not negotiating:
            if advertised and self.blob_verifier:
                advertised['import_key']['blob_verifier'] = 1
            # A downgraded relay can reject this key. Renegotiate with a plain
            # heartbeat next time, without replaying a file request.
            self.import_protocol = False
            reply = self.client.call('heartbeat', advertised)
            self.import_protocol = isinstance(reply, dict) and reply.get('import_protocol') == 1
            self.blob_verifier = self.import_protocol and reply.get('blob_verifier') == 1
        with self.connector._db(write=True) as con:
            con.execute('CREATE TABLE IF NOT EXISTS pc_relay_state (singleton INTEGER PRIMARY KEY CHECK(singleton=1), body TEXT NOT NULL)')
            heartbeat = {'last_success': self.connector.clock(), 'pid': os.getpid(),
                         'generation': self.connector._config(con)['generation']}
            con.execute('INSERT OR REPLACE INTO pc_relay_state VALUES (1,?)', (json.dumps(heartbeat),))
            self._schema(con)
            pending=[dict(r) for r in con.execute("SELECT * FROM pc_worker_receipts WHERE draft IS NOT NULL AND state IN ('awaiting_confirmation','expired','executing','sent','unknown','failed')")]
            # Keep immutable request tombstones; no source files are removed.
            con.execute("UPDATE pc_worker_receipts SET result=NULL,state='expired' WHERE expires<=? AND state NOT IN ('sent','unknown','expired') AND NOT (state='executing' AND draft IS NOT NULL)",(self.connector.clock(),))
        sender=PersonalWhatsAppSender(self.actions.whatsapp)
        for row in pending:
            if row['state']=='executing':
                status=sender.status(row['draft'])
                if status.get('state') not in ('sent','failed','unknown'):
                    status={'state':'unknown','retry_allowed':False}
            else:
                status=sender.status_for_draft(row['draft'])
            if status.get('state')=='unknown' and status.get('draft_id'):
                # Preserve the existing receipt. Only reread an authorized chat,
                # never dispatch or claim another message while reconciling.
                if sender.recheck_unknown(status['draft_id'], status['operation_id']):
                    continue
                status = sender.status(status['operation_id'])
            if status.get('state')=='sending':
                # A local manual sender may still hold the cross-process lock. A
                # durable marker without a live sender is never permission to retry.
                try:
                    with exclusive_file_lock(self.connector.private_root/'whatsapp-send',timeout=0):
                        status=sender.status_for_draft(row['draft'])
                        if status.get('state')=='sending':
                            status={'state':'unknown','retry_allowed':False}
                except FileLockTimeoutError:
                    continue
            if row['state']=='awaiting_confirmation' and status.get('recorded') is False:
                with self.connector._db() as con:
                    draft=con.execute('SELECT * FROM wa_drafts WHERE id=?',(row['draft'],)).fetchone()
                    if draft:
                        state=self.actions.whatsapp._draft_status(con, draft)
                        if state=='expired':
                            status={'state':'expired','sent':False,'retry_allowed':False}
                        if state in {'cancelled','revoked'}:
                            status={'state':'cancelled' if state=='cancelled' else 'failed',
                                    'error':state.upper(),'sent':False,'retry_allowed':False}
            if status.get('state') in {'sent','unknown','failed','cancelled','expired'}:
                self.client.call('send-status',{'job_id':row['job'],'result':status})
                with self.connector._db(write=True) as con:
                    con.execute('UPDATE pc_worker_receipts SET state=?,result=?,draft=NULL WHERE job=?',
                                (status['state'],json.dumps(status),row['job']))

    def _claim(self):
        value=self.client.call('claim',{});job=value.get('job')
        if job is None:return {'processed':False}
        if (not isinstance(job,dict) or set(job)!={'id','kind','args','expires_at','lease'} or
                not isinstance(job['id'],str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',job['id']) or
                type(job['expires_at']) not in {int,float} or job['expires_at']<=self.connector.clock() or
                job['kind'] not in PRIVATE_READS | {'import_chatgpt_file','get_latest_photo','send_whatsapp','list_whatsapp_files','whatsapp_status'} or not isinstance(job['args'],dict) or
                not isinstance(job['lease'],str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',job['lease'])):
            raise ConnectorError('INVALID_ARGUMENTS','Relay vrátil neplatnou nebo vypršelou úlohu.')
        result=self._cached(job)
        self.client.call('result',{'job_id':job['id'],'lease':job['lease'],'result':result})
        # Unknown with a draft stays linked until a bounded read-only check.
        if job['kind']=='send_whatsapp' and result['state'] in {'sent','failed'}:
            with self.connector._db(write=True) as con:
                con.execute('UPDATE pc_worker_receipts SET draft=NULL WHERE job=?',(job['id'],))
        return {'processed':True,'operation_id':job['id'],'state':result['state']}


def start_pairing(site_token,*,credentials=None,client_factory=RelayClient):
    if not isinstance(site_token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{16,256}',site_token):
        raise ConnectorError('INVALID_ARGUMENTS','Neplatný servisní údaj Sites.')
    value={'site_token':site_token,'agent_id':secrets.token_urlsafe(24),'agent_secret':secrets.token_urlsafe(32)}
    credentials=credentials or RelayCredentials()
    result=client_factory(value).call('pair/start',{'agent_id':value['agent_id'],'secret_hash':hashlib.sha256(value['agent_secret'].encode()).hexdigest()})
    if not isinstance(result.get('code'),str) or not re.fullmatch(r'\d{10}',result['code']):
        raise ConnectorError('RELAY_UNAVAILABLE','Párování nebylo potvrzené.')
    credentials.save(value)
    return {'code':result['code'],'expires_at':result['expires_at'],'approval_url':SITE}
