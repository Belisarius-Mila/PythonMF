"""Confirmed removal of dismissed payloads; preserve identities and live evidence."""
from __future__ import annotations

import hashlib
import json
import re

from app.file_persistence import exclusive_file_lock
from app.work_repository import RepositoryMutation
from .continuous_agent import ContinuousEmailAgent, _now

CONFIRMATION = "Potvrzuji globální brzdu: rozumím riziku a chci pokračovat."


def _referenced(value, ids):
    if isinstance(value, dict):
        return (set(value) & ids) | set().union(*(_referenced(v, ids) for v in value.values()), set())
    if isinstance(value, list):
        return set().union(*(_referenced(v, ids) for v in value), set())
    return {value} if isinstance(value, str) and value in ids else set()


def _plan(document):
    dismissed = {key: item for key, item in document['items'].items() if item.get('status') == 'dismissed'}
    linked = _referenced(document.get('followups', {}), set(dismissed))
    uncertain = {key for key, item in dismissed.items()
                 if item.get('reply', {}).get('status') in ('sending', 'delivery_unknown')}
    protected = linked | uncertain
    selected = {key: item for key, item in dismissed.items() if key not in protected and not item.get('history_compacted_at')}
    payload = json.dumps([selected, sorted(protected)], sort_keys=True, ensure_ascii=False).encode()
    return selected, {'fingerprint': hashlib.sha256(payload).hexdigest(), 'count': len(selected),
                      'protectedFollowupSources': len(linked), 'protectedUncertainReplies': len(uncertain),
                      'dismissedCount': len(dismissed)}


def preview(*, worker=None):
    return _plan((worker or ContinuousEmailAgent()).status())[1]


def execute(*, confirmation, fingerprint, request_id, worker=None):
    if confirmation != CONFIRMATION or not re.fullmatch(r'[a-zA-Z0-9_-]{12,80}', request_id):
        raise ValueError('Vyčištění vyžaduje přesnou globální větu a stabilní požadavek.')
    worker = worker or ContinuousEmailAgent()
    with exclusive_file_lock(worker.root / 'worker', timeout=0):
        def mutate(document):
            selected, plan = _plan(document)
            if plan['fingerprint'] != fingerprint:
                raise ValueError('Historie nebo její vazby se změnily; připrav nový náhled.')
            for item in selected.values():
                for key in ('message', 'assessment_history', 'assessment_context'):
                    item.pop(key, None)
                proposal = item.get('proposal', {})
                # The archive listing still needs its original metadata/title.
                item['proposal'] = {key: value for key, value in proposal.items()
                                    if key in ('important', 'metadata')}
                item['proposal']['reply_draft'] = ''
                reply = item.get('reply', {})
                for key in ('body', 'message_b64', 'confirmation_token'):
                    reply.pop(key, None)
                item['history_compacted_at'] = _now()
            return RepositoryMutation(document, result={**plan, 'compacted': len(selected)})
        result = worker.repository.transact(mutate, operation_id='email-history-' + request_id).result
        if result.get('fingerprint') != fingerprint:
            raise ValueError('Identita požadavku už patří jinému náhledu.')
        return result
