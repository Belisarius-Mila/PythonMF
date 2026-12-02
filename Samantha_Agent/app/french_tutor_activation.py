"""One synthetic teacher trial and a separately gated central-role activation.

Code is deployed first. Existing owned services must understand the new role
before the shared registry can contain it. No learner endpoint exposes this API.
"""
import ast
import hashlib
import json
from pathlib import Path
import plistlib

from app.communication import agent_roles
from app.communication.luna_release import http_call
from app.email.service_control import EmailServiceController
from app.file_persistence import atomic_write_json, exclusive_file_lock
from app.french_tutor_teacher import CodexFrenchTeacher, PROTOCOL, ROLE, validate_answer
from app.french_tutor_protocol import TutorError, identifier

PROJECT=Path(__file__).resolve().parents[1]
DEFAULT_ROOT=PROJECT/'data/private/french_tutor_activation'


def execution_digest():
    paths=('app/french_tutor_teacher.py','app/codex_appserver.py','app/routine_tasks.py','app/communication/agent_roles.py')
    return hashlib.sha256(json.dumps({p:hashlib.sha256((PROJECT/p).read_bytes()).hexdigest() for p in paths},sort_keys=True).encode()).hexdigest()


def parser_knows(path):
    constants={};known=set()
    for node in ast.parse(Path(path).read_text()).body:
        if not isinstance(node,ast.Assign) or len(node.targets)!=1 or not isinstance(node.targets[0],ast.Name):continue
        name=node.targets[0].id;value=node.value
        if isinstance(value,ast.Constant) and isinstance(value.value,str):constants[name]=value.value
        if name=='KNOWN_ROLES' and isinstance(value,ast.Call) and value.args and isinstance(value.args[0],ast.Set):
            known={constants.get(n.id) if isinstance(n,ast.Name) else n.value for n in value.args[0].elts if isinstance(n,(ast.Name,ast.Constant))}
    return ROLE in known


def consumer_readiness(project=PROJECT, *, email_controller=None, agents_dir=None):
    """Inspect registered owned service metadata; do not import or change copies."""
    roots={Path(project).resolve()}
    controller=email_controller or EmailServiceController(project=Path(project),root=Path(project)/'data/private/continuous_agent')
    status=controller.status()
    if status.get('installed'):
        if not status.get('owned'):return {'ready':False,'reason':'owned_email_service_unverified'}
        receipt=json.loads(controller.receipt_path.read_text());roots.add(Path(receipt['runtime']).resolve())
    directory=agents_dir or Path.home()/'Library/LaunchAgents'
    for path in directory.glob('com.samantha*.plist'):
        if path.is_symlink():return {'ready':False,'reason':'service_definition_alias'}
        record=plistlib.loads(path.read_bytes())
        if not str(record.get('Label','')).startswith('com.samantha'):continue
        # Other registered Samantha services usually run from the canonical tree.
        for arg in record.get('ProgramArguments',[]):
            if not isinstance(arg,str) or not arg.endswith('.py'):continue
            script=Path(arg)
            if not script.is_relative_to(Path(project).resolve()):continue
            for parent in list(script.parents)[:5]:
                if (parent/'app/communication/agent_roles.py').is_file():roots.add(parent);break
    checked=[]
    for root in sorted(roots):
        parser=root/'app/communication/agent_roles.py'
        if not parser.is_file() or not parser_knows(parser):return {'ready':False,'reason':'registered_role_parser_upgrade_required','checked':len(checked)}
        checked.append(hashlib.sha256(parser.read_bytes()).hexdigest())
    return {'ready':True,'parser_hashes':checked}


def probe(binding, *, request_id, confirmed=False, root=DEFAULT_ROOT, teacher_factory=CodexFrenchTeacher):
    if confirmed is not True:raise TutorError('Zkouška vyžaduje výslovný souhlas.')
    identifier(request_id);root=Path(root);home=root/request_id
    home.mkdir(parents=True,exist_ok=True,mode=0o700)
    with exclusive_file_lock(home/'trial',timeout=0):
        proof_path=home/'proof.json'
        fingerprint=hashlib.sha256(json.dumps(binding,sort_keys=True).encode()).hexdigest()
        if proof_path.exists():
            proof=json.loads(proof_path.read_text())
            if proof['binding_digest']!=fingerprint:raise TutorError('Původní zkouška měla jiné nastavení.')
            return proof
        config=home/'config/agent_roles.json'
        atomic_write_json(config,{'schema':1,'roles':{ROLE:binding}})
        agent_roles.load_role(config,role=ROLE)
        proof={'state':'sending','accepted':False,'binding_digest':fingerprint,'execution_digest':execution_digest(),'binding':binding,'model_calls':0}
        atomic_write_json(proof_path,proof)
        payload={'action':'chat','text':'Navrhni krátké procvičení francouzského parler v přítomném čase pro Janu. Použij dvě nebo tři úlohy, žádné nástroje.',
                 'answer':None,'mode':'writing','exercise':None,'recent_messages':[],'review_skills':[],
                 'vocabulary':[{'uid':'vfr-0512','fr':'parler','cz':'mluvit'}]}
        context=home/'empty';context.mkdir(mode=0o700,exist_ok=True)
        try:
            def before_send(stage,thread):
                proof.update(state=stage,thread_id=thread,model_calls=1)
                atomic_write_json(proof_path,proof)
            result=teacher_factory(roles_path=config)(payload,context,on_event=before_send)
            atomic_write_json(home/'response.json',result)
            value=validate_answer(json.loads(result['answer']),{'vfr-0512'},'chat')
            if not value['exercises']:raise TutorError('Zkouška nevytvořila výukový plán.')
            proof.update(state='passed',accepted=True,selection=result['selection'],usage=result['usage'],permission_profile=result['permission_profile'])
        except Exception as exc:
            proof.update(state='attention',error=type(exc).__name__)
        atomic_write_json(proof_path,proof)
        return proof


def activation_plan(request_id, *, root=DEFAULT_ROOT, config=agent_roles.CONFIG_PATH):
    identifier(request_id);home=Path(root)/request_id;proof=json.loads((home/'proof.json').read_text())
    if not proof.get('accepted') or proof.get('execution_digest')!=execution_digest():raise TutorError('Chybí platná skutečná zkouška tohoto učitele.')
    live=http_call('/api/french-tutor/state')
    if live.get('teacher_protocol')!=PROTOCOL or live.get('teacher_execution_digest')!=execution_digest():
        raise TutorError('Nejdřív registrovaně nasadit ověřený kód učitele; starý runtime se neaktivuje.')
    readiness=consumer_readiness()
    if not readiness['ready']:raise TutorError('Nejdřív registrovaně aktualizovat vlastněné runtime kopie pro nový parser rolí.')
    old=Path(config).read_bytes();document=json.loads(old)
    if ROLE in document['roles']:raise TutorError('Role už existuje; automaticky ji nepřepisuji.')
    binding=proof['binding'];document['roles'][ROLE]=binding
    plan={'request_id':request_id,'before_sha256':hashlib.sha256(old).hexdigest(),'after':document,'execution_digest':execution_digest(),'consumer_readiness':readiness}
    atomic_write_json(home/'activation-plan.json',plan)
    return {'ready':True,'request_id':request_id,'model':binding['preferred_model'],'before_sha256':plan['before_sha256']}


def activate(request_id, *, confirmed=False, root=DEFAULT_ROOT, config=agent_roles.CONFIG_PATH):
    if confirmed is not True:raise TutorError('Aktivace vyžaduje výslovné potvrzení.')
    identifier(request_id);home=Path(root)/request_id;plan=json.loads((home/'activation-plan.json').read_text())
    if plan['execution_digest']!=execution_digest() or not consumer_readiness()['ready']:raise TutorError('Podmínky aktivace se změnily.')
    live=http_call('/api/french-tutor/state')
    if live.get('teacher_protocol')!=PROTOCOL or live.get('teacher_execution_digest')!=execution_digest():raise TutorError('Ověřený runtime už není připravený.')
    with exclusive_file_lock(config):
        raw=Path(config).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=plan['before_sha256']:raise TutorError('Sdílené role se změnily; připrav nový plán, žádný nový modelový pokus.')
        atomic_write_json(home/'activation-before.json',json.loads(raw))
        # Atomic writer owns its own stable lock; do not recursively acquire it.
        from app.file_persistence import _atomic_write_bytes_unlocked
        _atomic_write_bytes_unlocked(Path(config),(json.dumps(plan['after'],ensure_ascii=False,indent=2)+'\n').encode())
    atomic_write_json(home/'activation.json',{'activated':True,'request_id':request_id,'role':ROLE})
    return {'activated':True,'role':ROLE}
