"""Owner-paired HTTP boundary; private Photos files never have bearer URLs."""
from http.cookies import SimpleCookie
import ipaddress
import json
import threading
from urllib.parse import urlsplit

from app.cockpit_frontend import load_frontend_page
from app.photo_library import PhotoLibrary, PhotoError
from app.photo_library_native import NativePhotoError

_LIBRARY = None
_LOCK = threading.Lock()


def library():
    global _LIBRARY
    with _LOCK:
        if _LIBRARY is None: _LIBRARY=PhotoLibrary()
        return _LIBRARY


def token(handler):
    cookie=SimpleCookie()
    try: cookie.load(handler.headers.get('Cookie',''))
    except Exception: return ''
    return cookie['samantha_photos'].value if 'samantha_photos' in cookie else ''


def loopback(host):
    try: return ipaddress.ip_address(urlsplit('//'+host).hostname).is_loopback
    except ValueError: return False


def send(handler, data, content_type='application/json; charset=utf-8', status=200, cookie=None, attachment=None):
    raw=json.dumps(data,ensure_ascii=False).encode() if isinstance(data,dict) else data
    handler.send_response(status)
    handler.send_header('Content-Type',content_type)
    handler.send_header('Cache-Control','private, no-store, max-age=0')
    handler.send_header('X-Content-Type-Options','nosniff')
    handler.send_header('Referrer-Policy','no-referrer')
    handler.send_header('Content-Length',str(len(raw)))
    if cookie is not None:
        secure='' if loopback(handler.headers.get('Host','')) else '; Secure'
        handler.send_header('Set-Cookie',f'samantha_photos={cookie}; Path=/api/photos; HttpOnly; SameSite=Strict{secure}; Max-Age={31536000 if cookie else 0}')
    if attachment: handler.send_header('Content-Disposition',f'attachment; filename="{attachment}"')
    handler.end_headers(); handler.wfile.write(raw)


def photo_get_route(parsed, handler, *, service=None):
    if parsed.path not in {'/photos','/photos/'} and not parsed.path.startswith('/api/photos/'): return False
    try:
        if parsed.query: raise PhotoError('Neplatný požadavek.')
        if parsed.path in {'/photos','/photos/'}:
            send(handler,load_frontend_page('photo_library').encode(),'text/html; charset=utf-8'); return True
        svc=service or library(); auth=token(handler)
        if parsed.path=='/api/photos/state':
            try: value=svc.state(auth)
            except PermissionError: value={'paired':False}
            send(handler,value); return True
        svc.owner(auth)
        parts=parsed.path.split('/')
        if len(parts)==5 and parts[3]=='jobs': send(handler,svc.job(auth,parts[4]))
        elif len(parts)==6 and parts[3]=='file':
            path=svc.file(auth,parts[4],parts[5])
            kind='image/jpeg' if path.suffix.lower() in {'.jpg','.jpeg'} else 'application/octet-stream'
            send(handler,path.read_bytes(),kind,attachment=None if parts[5]=='thumb' else 'fotografie'+path.suffix)
        else: send(handler,{'message':'Nenalezeno.'},status=404)
    except PermissionError as exc: send(handler,{'message':str(exc)},status=401)
    except (PhotoError,NativePhotoError) as exc: send(handler,{'message':str(exc)},status=400)
    except Exception: send(handler,{'message':'Fotografie nejsou dostupné.'},status=503)
    return True


def photo_post_route(parsed,handler,*,service=None):
    if not parsed.path.startswith('/api/photos/'): return False
    try:
        origin=urlsplit(handler.headers.get('Origin',''))
        host=handler.headers.get('Host','')
        if (origin.scheme not in {'http','https'} or origin.netloc!=host or origin.path not in {'','/'} or
                origin.query or origin.fragment or origin.username or (origin.scheme!='https' and not loopback(host))):
            raise PermissionError('Fotografie vyžadují požadavek ze stejné zabezpečené stránky.')
        if parsed.query: raise PhotoError('Neplatný požadavek.')
        data=handler.read_json()
        if not isinstance(data,dict): raise PhotoError('Neplatný požadavek.')
        svc=service or library(); auth=token(handler); action=parsed.path.removeprefix('/api/photos/')
        allowed={'pair':{'code','label'},'disconnect':set(),'pair-code':set(),'authorize':{'request_id'},
                 'search':{'request_id','query','start','end','offset'},'original':{'request_id','ids'},'tray':{'ids'},
                 'delete-prepare':{'kind','ids'},'delete-confirm':{'request_id','approval_id','confirmation'},
                 'verify':{'source_request_id'},'archive':{'ids','variant'}}
        if action not in allowed or set(data)!=allowed[action]: raise PhotoError('Neplatná akce nebo pole požadavku.')
        if action=='pair':
            result=svc.pair(data['code'],data['label']); send(handler,{'ok':True},cookie=result); return True
        svc.owner(auth)
        if action=='disconnect':
            svc.disconnect(auth); send(handler,{'ok':True},cookie=''); return True
        if action=='pair-code': result={'code':svc.pairing_code(),'expires_in':600}
        elif action in {'authorize','search','original'}:
            ident=data.pop('request_id'); result=svc.queue(auth,ident,action,data)
        elif action=='tray': result=svc.tray(auth,data['ids'])
        elif action=='delete-prepare': result=svc.prepare_delete(auth,data['kind'],data['ids'])
        elif action=='delete-confirm': result=svc.confirm_delete(auth,data['request_id'],data['approval_id'],data['confirmation'])
        elif action=='verify': result=svc.verify(auth,data['source_request_id'])
        elif action=='archive':
            raw=svc.archive(auth,data['ids'],data['variant']); send(handler,raw,'application/zip',attachment='fotografie.zip'); return True
        send(handler,result)
    except PermissionError as exc: send(handler,{'message':str(exc)},status=401)
    except (PhotoError,NativePhotoError) as exc: send(handler,{'message':str(exc)},status=400)
    except Exception: send(handler,{'message':'Požadavek se nedokončil. Ověř původní operaci v přehledu.'},status=503)
    return True
