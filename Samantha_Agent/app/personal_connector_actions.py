"""Typed SDK/relay entrypoints. Human confirmation and sending stay on the Mac."""
import base64
import io
from app.personal_connector import PersonalConnector, ConnectorError
from app.personal_connector_whatsapp import PersonalWhatsApp, check_id


def photo_preview(raw):
    """Bounded, re-encoded preview; source EXIF never leaves the Mac."""
    from PIL import Image, ImageOps
    with Image.open(io.BytesIO(raw)) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
        for width in (768,512,320,192):
            image.thumbnail((width,width))
            target=io.BytesIO(); image.save(target,format='JPEG',quality=72)
            data=target.getvalue()
            if len(data)<=64*1024:break
        else:raise ConnectorError('RESOURCE_LIMIT','Náhled fotografie překračuje mez.')
    return {'mime_type':'image/jpeg','data':base64.b64encode(data).decode('ascii')}


_MISSING = object()


class PersonalConnectorActions:
    def __init__(self, connector=None):
        self.connector = connector or PersonalConnector()
        self.whatsapp = PersonalWhatsApp(self.connector)

    def get_latest_photo(self, include_preview=True, directory='documents'):
        if type(include_preview) is not bool:
            raise ConnectorError('INVALID_ARGUMENTS', 'include_preview musí být boolean.')
        listing = self.connector.list_latest_photos(directory_id=directory, limit=1)
        if not listing['files']:
            return {'state':'empty','photo':None,'directory':directory,'mode':'live','macConnected':True}
        photo = listing['files'][0]
        result = {'state':'done','photo':photo,'directory':directory,'mode':'live','macConnected':True}
        if include_preview:
            # The bytes and hash come from one revalidated, no-symlink FD read.
            with self.connector._db() as con:
                config = self.connector._config(con)
                _,_,raw = self.connector._verified_reference(con,config,photo['file_id'],include_bytes=True)
            result['preview']=photo_preview(raw)
        return result

    def send_whatsapp(self, contact_alias, text="", photo_ids=_MISSING, request_id=None):
        """Request a send; never treat model text as human confirmation."""
        check_id(request_id)
        if photo_ids is _MISSING:
            photo_ids = []
        if (not isinstance(photo_ids, list) or len(photo_ids) > 1
                or not isinstance(text, str) or not (text.strip() or photo_ids)):
            raise ConnectorError('INVALID_ARGUMENTS','Zadej text nebo jednu fotografii.')
        contact=self.whatsapp.find_contact(contact_alias)
        draft=self.whatsapp.prepare(contact['contact_id'],text,photo_ids,request_id)
        if draft['state'] in {'sent','sending','unknown','failed'}:
            from app.personal_connector_send import PersonalWhatsAppSender
            original = PersonalWhatsAppSender(self.whatsapp).status_for_draft(draft['draft_id'])
            return {**original, 'request_id': request_id, 'operation_id': request_id}
        if draft['state'] != 'prepared':
            raise ConnectorError('EXPIRED' if draft['state']=='expired' else 'FORBIDDEN','Původní návrh už nelze znovu předat k odeslání.')
        return {'state':'awaiting_confirmation','operation_id':request_id,'request_id':request_id,
                'draft_id':draft['draft_id'],'digest':draft['digest'],
                'expires_at':draft['expires_at'],'recipient':draft['recipient'],
                'attachments':draft['attachments'],'sent':False,
                'confirmation_surface':'local_cockpit',
                'message':'Připraveno k odeslání. Na Macu otevři úplný náhled a potvrď konkrétní zprávu; tento požadavek sám nic neodeslal.'}

    def execute(self, kind, arguments):
        if not isinstance(arguments,dict):
            raise ConnectorError('INVALID_ARGUMENTS','Neplatné argumenty.')
        if kind in ('search_whatsapp_media', 'preview_whatsapp_media'):
            from app.personal_connector_media import search_media, preview_media
            action = search_media if kind == 'search_whatsapp_media' else preview_media
            return action(self.connector, arguments)
        if kind == 'search_whatsapp':
            from app.personal_connector_search import search_whatsapp
            allowed = {'contact_alias','all_allowed','keywords','from_date','to_date','limit','author','operator','from_time','to_time'}
            if ('keywords' not in arguments or not arguments.keys() <= allowed
                    or ('contact_alias' in arguments) == ('all_allowed' in arguments)
                    or ('all_allowed' in arguments and arguments['all_allowed'] is not True)
                    or any(value is None for value in arguments.values())):
                raise ConnectorError('INVALID_ARGUMENTS','Neplatné parametry hledání.')
            return search_whatsapp(self.connector, **arguments)
        if kind == 'send_whatsapp':
            arguments = {'text': '', 'photo_ids': [], **arguments}
        if kind == 'get_latest_photo':
            arguments = {'directory': 'documents', **arguments}
        fields={'get_latest_photo':{'include_preview','directory'},
                'send_whatsapp':{'contact_alias','text','photo_ids','request_id'}}
        if kind not in fields or set(arguments)!=fields[kind]:
            raise ConnectorError('INVALID_ARGUMENTS','Neznámý nástroj nebo pole.')
        return getattr(self,kind)(**arguments)
