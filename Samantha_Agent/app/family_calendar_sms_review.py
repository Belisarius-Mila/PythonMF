"""Explicit, exact-receipt SMS review. No sender, preflight, activation or retry."""
from __future__ import annotations

from datetime import datetime, timedelta
import re

from app.family_calendar_sms import CalendarSMS, digest, policy, message_for
from app.family_calendar_sms_transport import MessagesSMS, SMSOutcome
from app.file_persistence import exclusive_file_lock, FileLockTimeoutError
from app.work_repository import RepositoryMutation


def review_fingerprint(config, reference, record=None, *, event_key=None, day=None):
    evidence = record if record is not None else {'event_key': event_key, 'day': day}
    return digest({'policy': digest(policy(config)), 'reference': reference, 'evidence': evidence})


def review_actions(record):
    if record is None:
        return ['close']
    actions = []
    if (record['state'] in ('unknown', 'sending', 'sent', 'failed')
            and type(record.get('anchor')) is int and record['anchor'] >= 0):
        actions.append('verify')
    if record.get('review_state') == 'closed':
        if record['state'] not in ('sent', 'delivered'):
            actions.append('reopen')
    elif record['state'] in ('unknown', 'sending', 'not_sent', 'failed', 'cancelled'):
        actions.append('close')
    return actions


def review_sms_incident(*, action, incident_ref, fingerprint, confirmed, service=None):
    """Verify/close/reopen only a pinned original event; closing never means delivered."""
    from app.family_calendar_sms_monitor import inspect_calendar_sms
    service = service or CalendarSMS()
    result = {'ok': False, 'transport_called': False, 'writes_performed': False,
              'status': 'blocked', 'message': 'Požadavek na ověření nebo uzavření nebyl potvrzený.'}
    mutation_attempted = False
    try:
        if (confirmed is not True or action not in ('verify', 'close', 'reopen')
                or not isinstance(incident_ref, str) or not re.fullmatch('[0-9a-f]{64}', incident_ref)
                or not isinstance(fingerprint, str) or not re.fullmatch('[0-9a-f]{64}', fingerprint)):
            return {**result, 'sms_monitor': inspect_calendar_sms(service)}
        with exclusive_file_lock(service.root/'worker', timeout=0):
            config, now = service._config(), service._now()
            document = service._ledger()
            record = document['records'].get(incident_ref)
            event = None
            if record is None:
                due = now.replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(hours=1)
                if config['enabled'] and now >= due:
                    event = next((e for e in service._events(now)
                                  if digest([config['recipient_id'], e.event_key]) == incident_ref), None)
                if event is None:
                    raise ValueError('Unknown event')
            elif (record['kind'] != 'event' or record['policy'] != digest(policy(config))
                  or datetime.fromisoformat(record['at']) > now):
                raise ValueError('Unknown receipt')
            current_pin = review_fingerprint(config, incident_ref, record,
                event_key=event.event_key if event else None, day=now.date().isoformat())
            if current_pin != fingerprint:
                return {**result, 'status': 'stale', 'message': 'Stav se mezitím změnil. Zobrazuji aktuální výsledek.',
                        'sms_monitor': inspect_calendar_sms(service)}
            if action not in review_actions(record):
                raise ValueError('Unavailable action')
            before = dict(record) if record is not None else None
            updated = dict(record) if record is not None else {
                'state': 'cancelled', 'kind': 'event', 'attempt': 0, 'at': now.isoformat(),
                'policy': digest(policy(config)), 'phone': config['phone'],
                'text': message_for(config, event), 'event_key': event.event_key}
            message = ''
            if action == 'verify':
                outcome = (service.adapter or MessagesSMS()).verify(record['phone'], record['text'],
                    record['anchor'], attempts=1, sent_at=datetime.fromisoformat(record['at']))
                if (not isinstance(outcome, SMSOutcome) or outcome.state not in ('sent', 'delivered', 'failed')
                        or type(outcome.row_id) is not int or outcome.row_id <= record['anchor']
                        or outcome.service not in ('SMS', 'RCS')
                        or (record.get('row_id', 0) > 0 and outcome.row_id != record['row_id'])):
                    return {**result, 'status': 'unverified', 'message': 'Původní výsledek se nepodařilo prokázat. Nic se znovu neposlalo.',
                            'sms_monitor': inspect_calendar_sms(service)}
                updated.update(state=outcome.state, row_id=outcome.row_id, service=outcome.service)
                if outcome.state in ('sent', 'delivered') and record['state'] in ('unknown', 'sending', 'failed'):
                    updated.update(resolved_at=now.isoformat(), resolved_from_state=record['state'])
                elif outcome.state == 'failed':
                    updated.pop('resolved_at', None); updated.pop('resolved_from_state', None)
                message = {'sent': 'Odeslání původní zprávy je potvrzené.',
                           'delivered': 'Doručení původní zprávy je potvrzené.',
                           'failed': 'Původní zpráva má potvrzené selhání. Můžeš ji uzavřít bez dalšího odesílání.'}[outcome.state]
            elif action == 'close':
                previous = record['state'] if record else 'not_attempted'
                if updated['state'] == 'not_sent':
                    updated['state'] = 'cancelled'
                updated.update(review_state='closed', closed_at=now.isoformat(),
                    closed_from_state=updated.get('closed_from_state', previous),
                    closure_reason='user_closed_without_resend')
                message = 'Uzavřeno a přesunuto do archivu. Tato zpráva se znovu neodešle; doručení tím není potvrzené.'
            else:
                updated.update(review_state='open')
                message = 'Vráceno k prověření. Tím se nepovoluje nové odeslání zprávy.'
            if updated != before:
                def store(current):
                    if current['records'].get(incident_ref) != before:
                        raise ValueError('Receipt changed')
                    current['records'][incident_ref] = updated
                    return RepositoryMutation(current, result={'action': action, 'reference': incident_ref,
                        'at': now.isoformat(), 'previous_state': before['state'] if before else 'not_attempted'})
                mutation_attempted = True
                service.repo.transact(store, operation_id=f'sms-review:{action}:{incident_ref}:{fingerprint}')
                result['writes_performed'] = True
            result.update(ok=True, status='reviewed', message=message)
    except FileLockTimeoutError:
        result.update(status='busy', message='Původní zprávu právě zpracovává jiný běh. Obnov stav; nic se neopakuje.')
    except Exception:
        result.update(status='unverified', writes_performed=None if mutation_attempted else False,
            message='Výsledek požadavku se nepodařilo ověřit. Obnov stav; nic se znovu neposlalo.')
    return {**result, 'sms_monitor': inspect_calendar_sms(service)}
