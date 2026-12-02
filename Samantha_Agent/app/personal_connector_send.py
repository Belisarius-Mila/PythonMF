"""One human-confirmed native send, with durable no-replay receipts.

Only trusted local control may call confirm_send. Neither SDK nor MCP can
supply the confirmation. A timeout/crash never turns into another send.
"""
from pathlib import Path
import json
import os
import subprocess
from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.personal_connector import ConnectorError
from app.personal_connector_whatsapp import PersonalWhatsApp, check_id, encoded


class NativeWhatsAppTransport:
    def __init__(self, root):
        self.binary=Path(root)/'native/whatsapp-sender'

    def available(self):
        if not self.binary.is_file() or self.binary.is_symlink() or not os.access(self.binary,os.X_OK):return False
        proof=self.binary.parent/'acceptance.json'
        try:
            if proof.is_symlink():return False
            value=json.loads(proof.read_text())
            if not isinstance(value,dict):return False
            import hashlib
            accepted=(not proof.is_symlink() and value.get('attachment_preview_verified') is True
                      and value.get('binary_sha256')==hashlib.sha256(self.binary.read_bytes()).hexdigest())
            if not accepted:return False
            result=subprocess.run([str(self.binary),'--preflight'],capture_output=True,text=True,timeout=5,check=False)
            status=json.loads(result.stdout)
            return (result.returncode==0 and status.get('ax_trusted') is True
                    and status.get('app_running') is True
                    and value.get('whatsapp_version')==status.get('whatsapp_version'))
        except (OSError,ValueError,TypeError,subprocess.TimeoutExpired):return False

    def __call__(self, payload):
        if not self.available():
            raise ConnectorError('GUI_UNAVAILABLE','Místní WhatsApp adaptér ještě není sestavený a přejatý.')
        try:
            result=subprocess.run([str(self.binary)],input=encoded(payload),text=True,
                                  capture_output=True,timeout=60,check=False)
        except (OSError,subprocess.TimeoutExpired):
            return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
        try:value=json.loads(result.stdout)
        except (ValueError,TypeError):return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}
        # Never pass UI dumps, phone numbers or arbitrary stdout to the caller.
        if value.get('state')=='sent' and value.get('verified') is True:
            return {'state':'sent','verified':True}
        return {'state':'unknown','error':'UNKNOWN_SEND_STATE'}


class PersonalWhatsAppSender:
    def __init__(self, whatsapp=None, transport=None):
        self.wa=whatsapp or PersonalWhatsApp()
        self.transport=transport or NativeWhatsAppTransport(self.wa.connector.private_root)

    def _schema(self, con):
        con.execute('CREATE TABLE IF NOT EXISTS wa_sends (id TEXT PRIMARY KEY, draft TEXT UNIQUE NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL, result TEXT, created REAL NOT NULL)')

    @staticmethod
    def _view(row):
        return {'operation_id':row['id'],'draft_id':row['draft'],'state':row['state'],
                'sent':True if row['state']=='sent' else None if row['state'] in {'sending','unknown'} else False,
                'delivery_verified':row['state']=='sent','retry_allowed':False}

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
        if hasattr(self.transport,'available') and not self.transport.available():
            raise ConnectorError('GUI_UNAVAILABLE','Nejprve přejmi místní WhatsApp adaptér. Nic se neodeslalo.')
        try:
            with exclusive_file_lock(self.wa.connector.private_root/'whatsapp-send',timeout=0):
                return self._send_locked(data)
        except FileLockTimeoutError as exc:
            raise ConnectorError('BUSY','Jiné odesílání právě běží; nic se neopakuje.') from exc

    def _send_locked(self, data):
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
            if len(body['attachments'])!=1:
                raise ConnectorError('INVALID_ARGUMENTS','Automatický adaptér zatím přijímá právě jednu fotografii.')
            # Revalidated bytes are copied into a private, immutable send spool.
            item=body['attachments'][0]
            actual,_,raw=self.wa.connector._verified_reference(con,config,item['file_id'],include_bytes=True)
            if actual['sha256']!=item['sha256']:
                raise ConnectorError('FILE_CHANGED','Fotografie se změnila.')
            spool=self.wa.connector.private_root/'send-spool'
            if spool.is_symlink():raise ConnectorError('FORBIDDEN','Neplatný adresář příloh.')
            spool.mkdir(exist_ok=True,mode=0o700)
            folder=spool/data['request_id']
            folder.mkdir(parents=True,exist_ok=False,mode=0o700)
            filename=Path(item['name']).name
            if filename!=item['name'] or not filename or '\x00' in filename:
                raise ConnectorError('INVALID_ARGUMENTS','Neplatný název fotografie.')
            path=folder/filename
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            with os.fdopen(fd,'wb') as target:target.write(raw);target.flush();os.fsync(target.fileno())
            payload={'phone':body['recipient']['phone'],'text':body['text'],'file':str(path.resolve()),
                     'sha256':item['sha256'],'expires_at':row['expires'],'request_id':data['request_id'],
                     'generation':config['generation'],'digest':row['digest']}
            # Committed before any GUI action. A killed process leaves sending,
            # which is an unknown effect, never permission to call again.
            con.execute('INSERT INTO wa_sends VALUES (?,?,?,?,?,?)',(data['request_id'],row['id'],row['digest'],'sending',None,self.wa.clock()))
            con.execute("UPDATE wa_drafts SET state='sending' WHERE id=?",(row['id'],))
        try:result=self.transport(payload)
        except Exception:result={'state':'unknown'}
        state='sent' if result.get('state')=='sent' and result.get('verified') is True else 'unknown'
        with self.wa._transaction(enabled=False) as (con,_):
            con.execute('UPDATE wa_sends SET state=?,result=? WHERE id=?',(state,encoded({'state':state}),data['request_id']))
            con.execute('UPDATE wa_drafts SET state=? WHERE id=?',(state,data['draft_id']))
            row=con.execute('SELECT * FROM wa_sends WHERE id=?',(data['request_id'],)).fetchone()
            return {'recorded':True,**self._view(row)}
