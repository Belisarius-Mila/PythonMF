"""Durable external-call journal. A lost response never repeats a provider call."""
import base64
import hashlib
import json
from uuid import uuid4

from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.french_tutor_protocol import TutorError, TutorConflict, identifier, encode
from app.french_tutor_teacher import TutorNotDispatched, failure_evidence, PREPARING_MESSAGE


class TutorLiveMixin:
    def _live_schema(self, con):
        if 'status' not in {r['name'] for r in con.execute('PRAGMA table_info(lessons)')}:
            con.execute("ALTER TABLE lessons ADD COLUMN status TEXT NOT NULL DEFAULT 'active'")
        con.execute('CREATE TABLE IF NOT EXISTS effects (id TEXT PRIMARY KEY, digest TEXT NOT NULL, kind TEXT NOT NULL, lesson TEXT, revision INTEGER, position INTEGER, state TEXT NOT NULL, request TEXT NOT NULL, result TEXT, created REAL NOT NULL)')
        con.execute('CREATE TABLE IF NOT EXISTS speech_audio (key TEXT PRIMARY KEY, content BLOB NOT NULL)')
        con.execute('CREATE TABLE IF NOT EXISTS skill_labels (skill TEXT PRIMARY KEY, label TEXT NOT NULL)')

    @staticmethod
    def _has_table(con, table):
        return con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",(table,)).fetchone() is not None

    @staticmethod
    def _closed(row):
        return ('status' in row.keys() and row['status']!='active') or row['position']>=len(json.loads(row['queue']))

    def _live_flags(self):
        enabled=self.teacher.available()
        voice=self.voice.capabilities()
        return {'phase':'teacher','live_teacher':enabled,**voice,'microphone':enabled and voice['microphone'],'role_parser_ready':True,'teacher_protocol':__import__('app.french_tutor_teacher',fromlist=['PROTOCOL']).PROTOCOL,
                'teacher_execution_digest':__import__('app.french_tutor_activation',fromlist=['execution_digest']).execution_digest(),
                'notice':'Terra · francouzština pro Janu. Téma můžeš kdykoli změnit; výsledky zůstanou uložené.' if enabled else 'Základ učebny funguje. Živá Terra čeká na bezpečnou aktivaci své samostatné role.'}

    def _blocking_effects(self, con, lesson):
        if not self._has_table(con,'effects'):return []
        rows=con.execute("SELECT * FROM effects WHERE lesson IS ? AND state IN ('sending','unknown') ORDER BY created",(lesson['id'] if lesson else None,)).fetchall()
        # Only an explicit abandonment fences off older effects. A hint or
        # another revision change is never permission to repeat an unknown call.
        if lesson and 'status' in lesson.keys() and lesson['status']=='abandoned':
            rows=[r for r in rows if r['revision']>=lesson['revision']]
        return rows

    def _augment_state(self, con, data):
        data['chat']=[dict(role=r['role'],text=r['text']) for r in con.execute('SELECT role,text FROM (SELECT rowid,role,text FROM messages ORDER BY rowid DESC LIMIT 30) ORDER BY rowid')]
        if self._has_table(con,'skill_labels'):
            labels={r['skill']:r['label'] for r in con.execute('SELECT * FROM skill_labels')}
            for p in data['progress']:p['label']=labels.get(p['skill'],p['label'])
        data['proposal']=None
        try:lesson=self._lesson(con)
        except TutorError:lesson=None
        data['pending_operations']=[]
        for r in self._blocking_effects(con,lesson):
            request=json.loads(r['request']);result=json.loads(r['result'] or '{}')
            data['pending_operations'].append({'id':r['id'],'kind':r['kind'],'status':r['state'],
                'created':r['created'],'lesson_id':r['lesson'],'revision':r['revision'],
                'text':request.get('text') or request.get('answer') or '',
                'message':PREPARING_MESSAGE if r['state']=='sending' and r['kind'] in {'chat','answer'} else result.get('message') or 'Původní požadavek čeká na ověření.'})
        if self._has_table(con,'effects'):
            current=data.get('lesson')
            used={json.loads(r['snapshot']).get('proposal_id') for r in con.execute('SELECT snapshot FROM lessons')}
            for r in con.execute("SELECT id,result,revision FROM effects WHERE kind='chat' AND state='done' AND lesson IS ? ORDER BY created DESC,rowid DESC LIMIT 10",(current['id'] if current else None,)):
                if r['id'] in used or (current and current['closed'] and r['revision']<current['revision']-1):continue
                value=json.loads(r['result']).get('value',{})
                if value.get('exercises'):
                    data['proposal']={'id':r['id'],'title':value['topic_title'],'exercise_count':len(value['exercises'])};break
        return data

    def history_detail(self, lesson_id):
        identifier(lesson_id)
        if not self.db.exists():raise TutorError('Lekce nebyla nalezena.')
        with self._connect() as con:
            con.execute('BEGIN');row=self._lesson(con,lesson_id)
            result={'id':row['id'],'topic':json.loads(row['snapshot']).get('title',row['topic']),
                    'status':'abandoned' if 'status' in row.keys() and row['status']=='abandoned' else 'completed' if self._closed(row) else 'active','attempts':[],'unapplied':[]}
            snapshot=json.loads(row['snapshot']);queue=json.loads(row['queue'])
            for a in con.execute('SELECT position,answer,evaluation FROM attempts WHERE lesson=? ORDER BY position',(lesson_id,)):
                ex=snapshot['exercises'][queue[a['position']]]
                result['attempts'].append({'prompt':ex['prompt'],'answer':a['answer'],'evaluation':json.loads(a['evaluation'])})
            if self._has_table(con,'effects'):
                for e in con.execute("SELECT kind,state,request,result FROM effects WHERE lesson=? AND state IN ('stale','unknown')",(lesson_id,)):
                    request=json.loads(e['request']);result['unapplied'].append({'kind':e['kind'],'status':e['state'],'answer':request.get('answer'),'text':request.get('text'),'reply':json.loads(e['result'] or '{}').get('value',{}).get('reply'),'evaluation':json.loads(e['result'] or '{}').get('value',{}).get('evaluation')})
            return result

    def _effect_receipt(self, con, request_id):
        if not self._has_table(con,'effects'):return None
        row=con.execute('SELECT * FROM effects WHERE id=?',(request_id,)).fetchone()
        if row is None:return None
        terminal=row['state'] in {'done','stale','rejected'}
        result=json.loads(row['result']) if row['result'] else {}
        return {'recorded':terminal,'pending':row['state']=='sending','unknown':row['state']=='unknown',
                'operation':{'id':request_id,'status':row['state'],'message':PREPARING_MESSAGE if row['state']=='sending' and row['kind'] in {'chat','answer'} else result.get('message','')},
                'result':{k:v for k,v in result.items() if k in {'text','language','audio_url'}},
                'state':self._state(con) if terminal else None}

    def _proposal(self, con, ident):
        identifier(ident)
        row=con.execute("SELECT result FROM effects WHERE id=? AND kind='chat' AND state='done'",(ident,)).fetchone()
        if not row:raise TutorError('Návrh lekce není dostupný.')
        value=json.loads(row['result']).get('value',{})
        if not value.get('exercises'):raise TutorError('Tento dotaz neobsahoval plán lekce.')
        exs=[]
        for n,ex in enumerate(value['exercises']):
            exs.append({'key':'ai:'+ex['skill_key']+':'+hashlib.sha256(ex['label'].strip().casefold().encode()).hexdigest()[:12],'uid':ex['source_uids'][0] if ex['source_uids'] else '',
                        'topic':'custom','prompt':ex['prompt'],'instruction':ex['instruction'],
                        'prompt_language':ex.get('prompt_language','cs'),'answers':ex['accepted_answers'],
                        'hint':ex['accepted_answers'][0],'hint_explanation':ex['hint'],'label':value['topic_title']+' · '+ex['label'],'explanation':value['grammar']['rule']})
        progress={r['skill']:r for r in con.execute('SELECT * FROM progress')}
        def rank(ex):
            known=[progress[k] for k in (ex['key']+':writing',ex['key']+':spoken') if k in progress]
            due=min((r['due'] for r in known),default=0)
            return (0 if known and due<=self.clock() else 1 if not known else 2,due)
        exs.sort(key=rank)
        # Distinct repeated instances share one mastery key, but keep different prompts.
        frozen={f'{ex["key"]}:{n}':ex for n,ex in enumerate(exs)}
        return {'curriculum':'teacher-2','title':value['topic_title'],'grammar':value['grammar'],
                'catalog_revision':self.catalog_revision,'proposal_id':ident,'exercises':frozen},list(frozen)

    def _live_action(self, kind, data):
        common={'request_id','confirmed','lesson_id','revision'}
        fields={'chat':common|{'text'},'answer':common|{'answer'},
                'transcribe':common|{'audio_base64','mime_type'},'speak':common|{'target'}}
        if not isinstance(data,dict) or kind not in fields:raise TutorError('Neplatná akce.')
        permitted=fields[kind]
        if kind=='answer' and 'mode' in data:permitted=permitted|{'mode','transcription_id'}
        if set(data)!=permitted or data.get('confirmed') is not True:raise TutorError('Neplatná pole nebo nepotvrzená akce.')
        ident=identifier(data['request_id'])
        if data['lesson_id'] is not None:identifier(data['lesson_id'])
        if type(data['revision']) is not int or data['revision']<0:raise TutorError('Neplatná verze lekce.')
        for field in ('text','answer'):
            if field in data and (not isinstance(data[field],str) or not data[field].strip() or len(data[field])>2000):raise TutorError('Text musí mít 1 až 2000 znaků.')
        if kind in {'chat','answer'} and not self.teacher.available():raise TutorError('Role Terry ještě není aktivovaná.')
        if kind=='transcribe':
            if not self.teacher.available() or not self.voice.capabilities()['microphone']:raise TutorError('Francouzský přepis není připravený.')
            from app.speech.transcribe import decode_audio_base64,normalize_mime_type
            normalize_mime_type(data['mime_type']);raw=decode_audio_base64(data['audio_base64'],max_bytes=6*1024*1024)
        if kind=='speak' and (not self.voice.capabilities()['speech_available'] or not isinstance(data['target'],str) or (data['target'] not in {'answer','grammar','feedback'} and data['target'] not in {f'form:{i}' for i in range(12)})):
            raise TutorError('Tento francouzský poslech není dostupný.')
        fingerprint=hashlib.sha256(encode({'kind':kind,'data':data}).encode()).hexdigest()
        self._safe_storage()
        if self.db.exists():
            with self._connect() as con:
                if self._has_table(con,'effects'):
                    prior=con.execute('SELECT digest FROM effects WHERE id=?',(ident,)).fetchone()
                    if prior:
                        if prior['digest']!=fingerprint:raise TutorConflict('ID už patří jiné akci.')
                        return self._effect_response(con,ident)
        self.root.mkdir(parents=True,exist_ok=True,mode=0o700)
        try:
            with exclusive_file_lock(self.root/'provider-worker',timeout=0):
                with self.release_admission(), self._connect(write=True) as con:
                    if con.execute('SELECT 1 FROM operations WHERE id=?',(ident,)).fetchone():raise TutorConflict('ID už patří jiné akci.')
                    previous=con.execute('SELECT * FROM effects WHERE id=?',(ident,)).fetchone()
                    if previous:
                        if previous['digest']!=fingerprint:raise TutorConflict('ID už patří jiné akci.')
                        return self._effect_response(con,ident)
                    try:row=self._lesson(con)
                    except TutorError:row=None
                    if (row is None and (data['lesson_id'] is not None or data['revision']!=0)) or (row and (row['id']!=data['lesson_id'] or row['revision']!=data['revision'])):
                        raise TutorConflict('Lekce se změnila. Text zachovej a obnov stav.')
                    if row is None and kind!='chat':raise TutorError('Nejdřív začni lekci.')
                    if row and kind!='chat' and self._closed(row):raise TutorConflict('Toto téma už je ukončené.')
                    lesson=row['id'] if row else None;position=row['position'] if row else -1
                    ex=json.loads(row['snapshot'])['exercises'][json.loads(row['queue'])[position]] if row and not self._closed(row) else None
                    if self._blocking_effects(con,row):
                        raise TutorConflict('Původní placená akce ještě není potvrzená. Nic znovu neposílám.')
                    if kind=='answer':
                        if con.execute('SELECT 1 FROM attempts WHERE lesson=? AND position=?',(lesson,position)).fetchone():raise TutorConflict('Odpověď je už vyhodnocená.')
                        mode=data.get('mode','writing')
                        if mode not in {'writing','spoken'}:raise TutorError('Neplatný režim odpovědi.')
                        if mode=='spoken':
                            trans=con.execute("SELECT * FROM effects WHERE id=? AND kind='transcribe' AND state='done'",(identifier(data.get('transcription_id')),)).fetchone()
                            if not trans or trans['lesson']!=lesson or trans['position']!=position:raise TutorError('Potvrzený přepis nepatří tomuto zadání.')
                        elif 'transcription_id' in data and data['transcription_id'] is not None:raise TutorError('Psaná odpověď nemá hlasový podklad.')
                    stored={k:v for k,v in data.items() if k!='audio_base64'}
                    if kind=='transcribe':stored['audio_sha256']=hashlib.sha256(raw).hexdigest()
                    if kind=='speak':
                        target=data['target']
                        if target=='answer':
                            con.execute('UPDATE lessons SET hinted=1,revision=revision+1 WHERE id=?',(lesson,))
                            text=ex['hint'];data=dict(data,revision=row['revision']+1)
                        elif target=='feedback':
                            attempt=con.execute('SELECT evaluation FROM attempts WHERE lesson=? AND position=?',(lesson,position)).fetchone()
                            if not attempt:raise TutorError('Nejdřív odešli odpověď.')
                            text=json.loads(attempt['evaluation'])['expected']
                        else:
                            snapshot=json.loads(row['snapshot']);g=snapshot.get('grammar')
                            if g is None:
                                from app.french_tutor_curriculum import grammar
                                g=grammar(row['topic'])
                            if target.startswith('form:'):
                                index=int(target.split(':')[1])
                                if index>=len(g['forms']):raise TutorError('Tento tvar není v přehledu.')
                                form=g['forms'][index];text=form['person']+('' if form['person'].endswith(("'",'’')) else ' ')+form['form']
                            else:text=g['example'].split(' — ')[0]
                            con.execute('UPDATE lessons SET hinted=1,revision=revision+1 WHERE id=?',(lesson,));data=dict(data,revision=row['revision']+1)
                        if not text or len(text)>1500:raise TutorError('Pro poslech vyber kratší francouzský text.')
                        stored['speech_text']=text
                    con.execute('INSERT INTO effects VALUES (?,?,?,?,?,?,?,?,?,?)',(ident,fingerprint,kind,lesson,data['revision'],position,'sending',encode(stored),None,self.clock()))
                    if kind in {'chat','answer'}:
                        payload=self._teacher_payload(con,kind,data,ex)
                        stored['known_uids']=[i['uid'] for i in payload['vocabulary']]
                        con.execute('UPDATE effects SET request=? WHERE id=?',(encode(stored),ident))
                    else:payload=None
                # The durable sending marker exists before the sole external call.
                try:
                    if kind in {'chat','answer'}:
                        context=self.root/'teacher-calls'/ident;context.mkdir(parents=True,exist_ok=True,mode=0o700)
                        result=self.teacher(payload,context)
                        # Preserve a delivered answer before semantic validation; never pay again to inspect it.
                        with self._connect(write=True) as con:
                            con.execute('UPDATE effects SET result=? WHERE id=?',(encode(result),ident))
                        try:
                            from app.french_tutor_teacher import validate_answer
                            value=result.get('value') if 'value' in result else json.loads(result['answer'])
                            result={**result,'value':validate_answer(value,{i['uid'] for i in payload['vocabulary']},kind)}
                        except (TutorError,ValueError,TypeError,KeyError):
                            with self._connect(write=True) as con:
                                result={**result,'message':'Terra odpověděla, ale formát výsledku vyžaduje kontrolu. Původní pokus automaticky neopakuji.'}
                                con.execute("UPDATE effects SET state='rejected',result=? WHERE id=?",(encode(result),ident))
                                return self._effect_response(con,ident)

                    elif kind=='transcribe':result=self.voice.transcribe(data['audio_base64'],data['mime_type'])
                    else:
                        key=hashlib.sha256(stored['speech_text'].encode()).hexdigest()
                        with self._connect() as con:cached=con.execute('SELECT content FROM speech_audio WHERE key=?',(key,)).fetchone()
                        audio=bytes(cached['content']) if cached else self.voice.speak(stored['speech_text'])
                        result={'audio_url':'/api/french-tutor/speech/'+ident}
                    with self._connect(write=True) as con:
                        original=con.execute('SELECT * FROM effects WHERE id=?',(ident,)).fetchone()
                        try:current=self._lesson(con)
                        except TutorError:current=None
                        same=(current is None and lesson is None) or (current and current['id']==lesson and current['revision']==original['revision'] and (kind=='chat' or not self._closed(current)))
                        state='done' if same else 'stale'
                        if same and kind=='chat':
                            con.execute('INSERT INTO messages VALUES (?,?,?,?)',(lesson or 'setup','user',data['text'],self.clock()))
                            con.execute('INSERT INTO messages VALUES (?,?,?,?)',(lesson or 'setup','teacher',result['value']['reply'],self.clock()))
                            if current:con.execute('UPDATE lessons SET revision=revision+1 WHERE id=?',(lesson,))
                        elif same and kind=='answer':self._apply_teacher_grade(con,current,ex,data,result['value']['evaluation'],ident)
                        elif kind=='speak':con.execute('INSERT OR IGNORE INTO speech_audio VALUES (?,?)',(key,audio))
                        if state=='stale':result={**result,'message':'Výsledek patří dřívějšímu tématu; je zachovaný v jeho historii. Nové téma se nezměnilo.'}
                        con.execute('UPDATE effects SET state=?,result=? WHERE id=?',(state,encode(result),ident))
                        return self._effect_response(con,ident)
                except TutorNotDispatched as exc:
                    with self._connect(write=True) as con:
                        result={'message':str(exc),'dispatch_state':'not_dispatched',
                                'failure':exc.evidence}
                        con.execute("UPDATE effects SET state='rejected',result=? WHERE id=?",(encode(result),ident))
                        return self._effect_response(con,ident)
                except Exception as exc:
                    with self._connect(write=True) as con:
                        row_result=con.execute('SELECT result FROM effects WHERE id=?',(ident,)).fetchone()
                        saved=json.loads(row_result['result'] or '{}')
                        saved['failure']=failure_evidence(exc,'provider')
                        con.execute("UPDATE effects SET state='unknown',result=? WHERE id=?",(encode({**saved,'message':'Původní akce nemá potvrzený výsledek; automaticky ji neopakuji.'}),ident))
                    raise RuntimeError('Původní akce nemá potvrzený výsledek. Použij Obnovit stav.') from None
        except FileLockTimeoutError:
            raise TutorConflict('Učitel právě zpracovává jinou akci. Rozpracovaný text zůstává.') from None

    def _recover_teacher_operation(self,ident):
        """Read an existing Codex turn only; replay is never a recovery mechanism."""
        if not hasattr(self.teacher,'recover') or not self.db.exists():return
        with self._connect() as con:
            if not self._has_table(con,'effects'):return
            row=con.execute("SELECT * FROM effects WHERE id=? AND kind IN ('chat','answer') AND state IN ('sending','unknown')",(ident,)).fetchone()
            if row is None:return
        try:
            with exclusive_file_lock(self.root/'provider-worker',timeout=0):
                result=self.teacher.recover(self.root/'teacher-calls'/ident)
                if result is None:return
                if result.get('pending') is True:return 'running'
                with self._connect(write=True) as con:
                    row=con.execute('SELECT * FROM effects WHERE id=?',(ident,)).fetchone()
                    if row['state'] not in {'sending','unknown'}:return
                    if result.get('dispatch_state')=='not_dispatched':
                        con.execute("UPDATE effects SET state='rejected',result=? WHERE id=?",(encode(result),ident))
                        return
                    con.execute('UPDATE effects SET result=? WHERE id=?',(encode(result),ident))
                try:
                    from app.french_tutor_teacher import validate_answer
                    data=json.loads(row['request'])
                    result['value']=validate_answer(json.loads(result['answer']),set(data['known_uids']),row['kind'])
                except (TutorError,ValueError,TypeError,KeyError):
                    with self._connect(write=True) as con:
                        con.execute("UPDATE effects SET state='rejected',result=? WHERE id=?",(encode({**result,'message':'Dohledaný formát vyžaduje kontrolu; pokus se neopakuje.'}),ident))
                    return
                with self._connect(write=True) as con:
                    original=self._lesson(con,row['lesson']) if row['lesson'] else None
                    try:current=self._lesson(con)
                    except TutorError:current=None
                    same=(current is None and original is None) or (current and original and current['id']==original['id'] and current['revision']==row['revision'] and (row['kind']=='chat' or not self._closed(current)))
                    if same and row['kind']=='chat':
                        con.execute('INSERT INTO messages VALUES (?,?,?,?)',(row['lesson'] or 'setup','user',data['text'],self.clock()))
                        con.execute('INSERT INTO messages VALUES (?,?,?,?)',(row['lesson'] or 'setup','teacher',result['value']['reply'],self.clock()))
                        if current:con.execute('UPDATE lessons SET revision=revision+1 WHERE id=?',(current['id'],))
                    elif same:
                        ex=json.loads(original['snapshot'])['exercises'][json.loads(original['queue'])[row['position']]]
                        self._apply_teacher_grade(con,current,ex,data,result['value']['evaluation'],ident)
                    if not same:result['message']='Dohledaný rozbor je v historii původního tématu. Nové téma se nezměnilo.'
                    con.execute('UPDATE effects SET state=?,result=? WHERE id=?',('done' if same else 'stale',encode(result),ident))
        except Exception:
            # Unavailable readback leaves the original ID blocked, without another turn/start.
            return

    def _effect_response(self, con, ident):
        receipt=self._effect_receipt(con,ident)
        return {**self._state(con),'operation':receipt['operation'],'result':receipt['result']}

    def _teacher_payload(self, con, kind, data, ex):
        recent=[dict(role=r['role'],text=r['text'][:500]) for r in con.execute('SELECT role,text FROM messages ORDER BY rowid DESC LIMIT 6')][::-1]
        text=data.get('text','')
        chosen=sorted(self.items,key=lambda i:(0 if ex and i['uid']==ex['uid'] else 1 if i['fr'].casefold() in text.casefold() else 2))[:30]
        labels={r['skill']:r['label'] for r in con.execute('SELECT * FROM skill_labels')}
        from app.french_tutor_curriculum import skill_label
        skills=[dict(skill=r['skill'],label=labels.get(r['skill'],skill_label(r['skill'],self.items)),misses=r['misses'],checks=r['checks'],helped=r['helped'],independent=r['independent']) for r in con.execute('SELECT * FROM progress ORDER BY due LIMIT 12')]
        return {'action':kind,'text':text,'answer':data.get('answer'),'mode':data.get('mode','writing'),
                'exercise':ex,'recent_messages':recent,'vocabulary':chosen,'review_skills':skills,
                'planning_guidance':'Uživatel může vybrat libovolné sloveso, čas či způsob, předložky, spojky a souvětí, číslovky nebo jiné téma. Respektuj přesnou domluvu i způsob procvičování. Při nejasnosti se zeptej; při dostatečném zadání vrať plán. Předchozí téma není nutné dokončit.',
                'previous_topics':[dict(title=json.loads(r['snapshot']).get('title',r['topic']),answered=r['answered']) for r in con.execute('SELECT l.topic,l.snapshot,(SELECT COUNT(*) FROM attempts a WHERE a.lesson=l.id) answered FROM lessons l ORDER BY l.created DESC,l.rowid DESC LIMIT 5')]}


    def _apply_teacher_grade(self, con, row, ex, data, value, ident):
        verdict=value['verdict'];mode=data.get('mode','writing')
        issues=[i for i in value['issues'] if i['kind']!='pronunciation' and not (mode=='spoken' and i['kind']=='spelling')]
        if mode=='spoken' and verdict=='incorrect' and (not issues or any(i['kind']=='grammar' for i in issues)):
            verdict='uncertain'
        final='correct' if verdict=='correct' else 'incorrect' if verdict=='incorrect' else 'check'
        evaluation={'verdict':final,'teacher_verdict':verdict,'expected':value['expected'] or ex['answers'][0],
                    'message':value['message'],'explanation':value['explanation'],'issues':issues,
                    'helped':bool(row['hinted']),'mode':mode}
        if mode=='spoken':evaluation['voice_notice']='Hodnotím potvrzený přepis, nikoli výslovnost nebo neslyšitelné koncovky.'
        con.execute('INSERT INTO attempts VALUES (?,?,?,?,?,?)',(row['id'],row['position'],ident,data['answer'],encode(evaluation),self.clock()))
        self._record_progress(con,ex,final,bool(row['hinted']),self.clock(),mode=mode)
        if ex.get('label'):con.execute('INSERT OR REPLACE INTO skill_labels VALUES (?,?)',(ex['key']+':'+mode,ex['label']))
        queue=json.loads(row['queue'])
        if final!='correct' and len(queue)<20:
            queue.insert(min(row['position']+3,len(queue)),queue[row['position']])
            con.execute('UPDATE lessons SET queue=? WHERE id=?',(encode(queue),row['id']))
        con.execute('UPDATE lessons SET revision=revision+1 WHERE id=?',(row['id'],))

    def speech_bytes(self, ident):
        identifier(ident)
        if not self.db.exists():raise TutorError('Poslech není dostupný.')
        with self._connect() as con:
            row=con.execute("SELECT request FROM effects WHERE id=? AND kind='speak' AND state IN ('done','stale')",(ident,)).fetchone()
            if row:
                key=hashlib.sha256(json.loads(row['request'])['speech_text'].encode()).hexdigest()
                audio=con.execute('SELECT content FROM speech_audio WHERE key=?',(key,)).fetchone()
                if audio:return bytes(audio['content'])
        raise TutorError('Poslech není dostupný.')
