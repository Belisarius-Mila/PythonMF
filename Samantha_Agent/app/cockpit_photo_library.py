"""Photos HTTP boundary uses the existing Cockpit access rules."""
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


def loopback(host):
    try: return ipaddress.ip_address(urlsplit('//'+host).hostname).is_loopback
    except ValueError: return False


def send(handler, data, content_type='application/json; charset=utf-8', status=200, attachment=None):
    raw=json.dumps(data,ensure_ascii=False).encode() if isinstance(data,dict) else data
    handler.send_response(status)
    handler.send_header('Content-Type',content_type)
    handler.send_header('Cache-Control','private, no-store, max-age=0')
    handler.send_header('X-Content-Type-Options','nosniff')
    handler.send_header('Referrer-Policy','no-referrer')
    handler.send_header('Content-Length',str(len(raw)))
    if attachment: handler.send_header('Content-Disposition',f'attachment; filename="{attachment}"')
    handler.end_headers(); handler.wfile.write(raw)


def photo_get_route(parsed, handler, *, service=None):
    if parsed.path not in {'/photos','/photos/'} and not parsed.path.startswith('/api/photos/'): return False
    try:
        if parsed.query: raise PhotoError('Neplatný požadavek.')
        if parsed.path in {'/photos','/photos/'}:
            send(handler,load_frontend_page('photo_library').encode(),'text/html; charset=utf-8'); return True
        svc=service or library()
        if parsed.path=='/api/photos/review':
            send(handler,svc.review.view()); return True
        if parsed.path=='/api/photos/state':
            send(handler,svc.state()); return True
        parts=parsed.path.split('/')
        if len(parts)==5 and parts[3]=='review' and parts[4].isascii() and parts[4].isdigit() and len(parts[4])<=8:
            send(handler,svc.review.view(int(parts[4])))
        elif len(parts)==5 and parts[3]=='jobs': send(handler,svc.job(parts[4]))
        elif len(parts)==6 and parts[3]=='review-image':
            send(handler,svc.review.picture(parts[4],parts[5]),'image/jpeg')
        elif len(parts)==6 and parts[3]=='file':
            path=svc.file(parts[4],parts[5])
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
        svc=service or library(); action=parsed.path.removeprefix('/api/photos/')
        allowed={'review-start':{'request_id'},'review-retry':{'request_id','batch'},'review-decision':{'ids','versions','decision'},
                 'review-verify':{'request_id','ids','versions'},'review-delete-prepare':{'ids','versions'},
                 'review-delete':{'request_id','approval_id','ids','versions'},
                 'search-control':{'request_id','action','quote'},'authorize':{'request_id'},
                 'search':{'request_id','query','start','end','offset'},'original':{'request_id','ids'},'tray':{'ids'},
                 'delete-prepare':{'kind','ids'},'delete-confirm':{'request_id','approval_id','confirmation'},
                 'verify':{'source_request_id'},'archive':{'ids','variant'}}
        if action == 'review-start' and 'after' in data:
            allowed[action] = {'request_id','after'}
            if not isinstance(data['after'],str): raise PhotoError('Neplatná předchozí sada.')
        if action not in allowed or set(data)!=allowed[action]: raise PhotoError('Neplatná akce nebo pole požadavku.')
        if action=='review-start': result=svc.review.start(data['request_id'],data.get('after'))
        elif action=='review-retry': result=svc.review.retry(data['request_id'],data['batch'])
        elif action=='review-verify': result=svc.review.verify_originals(data['request_id'],data['ids'],data['versions'])
        elif action=='review-decision': result=svc.review.decide(data['ids'],data['versions'],data['decision'])
        elif action=='review-delete-prepare':
            if not isinstance(data['versions'],list): raise PhotoError('Chybí verze vybraných náhledů.')
            result=svc.prepare_delete('icloud',data['ids'],review_versions=data['versions'])
        elif action=='review-delete':
            result=svc.delete_marked(data['request_id'],data['approval_id'],data['ids'],data['versions'])
        elif action=='search-control':
            request_id=data['request_id']
            from app.photo_library_native import request_id as validate_id
            validate_id(request_id)
            if not svc.vision:raise PhotoError('Vizuální hledání není zapnuté.')
            result=svc.vision.control(request_id,data['action'],data['quote'])
        elif action in {'authorize','search','original'}:
            ident=data.pop('request_id'); result=svc.queue(ident,action,data)
        elif action=='tray': result=svc.tray(data['ids'])
        elif action=='delete-prepare': result=svc.prepare_delete(data['kind'],data['ids'])
        elif action=='delete-confirm': result=svc.confirm_delete(data['request_id'],data['approval_id'],data['confirmation'])
        elif action=='verify': result=svc.verify(data['source_request_id'])
        elif action=='archive':
            raw=svc.archive(data['ids'],data['variant']); send(handler,raw,'application/zip',attachment='fotografie.zip'); return True
        send(handler,result)
    except PermissionError as exc: send(handler,{'message':str(exc)},status=401)
    except (PhotoError,NativePhotoError) as exc: send(handler,{'message':str(exc)},status=400)
    except Exception: send(handler,{'message':'Požadavek se nedokončil. Ověř původní operaci v přehledu.'},status=503)
    return True
