"""Read-only evidence of expected calendar SMS outcomes; never call a transport."""
from __future__ import annotations

from datetime import datetime, timedelta

from app.family_calendar_sms import CalendarSMS, TZ, digest, policy
from app.family_calendar_sms_review import review_actions, review_fingerprint


REASONS = {
    'not_attempted': 'Od plánovaného času uplynula hodina, ale chybí doklad pokusu.',
    'preflight_unavailable': 'Kontrola přístupu ke Zprávám selhala před odesláním. Ověřit oprávnění a dostupnost Zpráv v macOS.',
    'permission_denied': 'Systém odmítl přístup potřebný pro odeslání.',
    'not_sent': 'Zpráva prokazatelně nebyla odeslána.',
    'unknown': 'Výsledek není ověřený. Původní pokus se nesmí automaticky opakovat.',
    'sending': 'Záměr odeslání existuje, ale konečný výsledek není doložen. Neopakovat.',
    'failed': 'Zprávy zaznamenaly neúspěšné odeslání.',
    'cancelled': 'Upozornění bylo zrušené bez odeslání. Tím se nepovoluje nový pokus.',
}


def inspect_calendar_sms(service: CalendarSMS | None = None) -> dict:
    service = service or CalendarSMS()
    now = service._now()
    base = {'ok': False, 'read_only': True, 'transport_called': False,
            'writes_performed': False, 'checked_at': now.isoformat(),
            'task': 'Rodinný kalendář — SMS', 'coverage': 'Rodinné SMS; ostatní automatizace tento přehled neověřuje.',
            'state': 'unverified', 'message': 'Výsledek rodinných SMS se nepodařilo ověřit.',
            'active_problem_count': 0, 'missed_count': 0, 'archive_count': 0,
            'issues': [], 'archive': [], 'pending_verifications': []}
    try:
        if not service.config_path.exists():
            return {**base, 'ok': True, 'state': 'not_configured', 'message': 'Rodinné SMS nejsou nastavené.'}
        config = service._config()
        records = {key: r for key, r in service._ledger()['records'].items()
                   if r['kind'] == 'event' and r['policy'] == digest(policy(config))}
        expected = {digest([config['recipient_id'], e.event_key]) for e in service._events(now)} if config['enabled'] else set()
        due = now.replace(hour=9, minute=0, second=0, microsecond=0)
        issues, archive, pending = [], [], []
        today_records = []
        for key, record in records.items():
            at = datetime.fromisoformat(record['at']).astimezone(TZ)
            if at > now:
                raise ValueError('Future receipt')
            if any(datetime.fromisoformat(record[field]).astimezone(TZ) > now
                   for field in ('closed_at', 'resolved_at') if record.get(field)):
                raise ValueError('Future review')
            state = record['state']
            identity = {'incident_ref': key, 'fingerprint': review_fingerprint(config, key, record),
                        'actions': review_actions(record)}
            if key in expected:
                today_records.append(state)
            closed = record.get('review_state') == 'closed'
            resolved = bool(record.get('resolved_at')) and state in ('sent', 'delivered')
            if state == 'sent' and not closed and not resolved:
                pending.append({**identity, 'state': state, 'last_attempt_at': at.isoformat(),
                    'expected_at': at.replace(hour=9, minute=0, second=0, microsecond=0).isoformat(),
                    'attempt_count': record['attempt']})
            if state not in ('not_sent', 'failed', 'sending', 'unknown', 'cancelled') and not closed and not resolved:
                continue
            missed = (at.date() < now.date() and state in ('not_sent', 'failed')
                      and record.get('review_state') != 'open')
            archived = closed or resolved or missed
            reason = record.get('failure_code')
            if reason not in REASONS:
                reason = 'preflight_unavailable' if state == 'not_sent' and 'anchor' not in record else state
            reason_text = REASONS.get(reason, '')
            if closed:
                reason_text = ('Uzavřeno bez dalšího odesílání. ' +
                    ({'sent': 'Odeslání bylo následně potvrzené.', 'delivered': 'Doručení bylo následně potvrzené.'}.get(state)
                     or 'Doručení tím není potvrzené.'))
            elif resolved:
                reason_text = 'Původní problém byl vyřešen ověřením ' + ('doručení.' if state == 'delivered' else 'odeslání.')
            (archive if archived else issues).append({**identity, 'state': 'missed' if missed and not closed else state,
                           'reason': reason_text, 'archive_reason': 'closed' if closed else 'resolved' if resolved else 'expired' if missed else '',
                           'expected_at': at.replace(hour=9, minute=0, second=0, microsecond=0).isoformat(),
                           'last_attempt_at': at.isoformat(), 'attempt_count': record['attempt'],
                           'historical': bool(archived)})
        missing = expected - records.keys()
        if now >= due + timedelta(hours=1):
            events = {digest([config['recipient_id'], e.event_key]): e for e in service._events(now)}
            issues.extend({'state': 'not_attempted', 'reason': REASONS['not_attempted'],
                           'expected_at': due.isoformat(), 'last_attempt_at': None,
                           'attempt_count': 0, 'historical': False, 'incident_ref': key, 'actions': ['close'],
                           'fingerprint': review_fingerprint(config, key, event_key=events[key].event_key,
                                                             day=now.date().isoformat())} for key in missing)
        active = len(issues)
        missed = len(archive)
        today_closed = sum(records[key].get('review_state') == 'closed' and records[key]['state'] not in ('sent', 'delivered')
                           for key in expected & records.keys())
        if active:
            state, message = 'attention', f'Rodinné SMS: nevyřešené výsledky ({active}). Je potřeba kontrola.'
        elif not config['enabled']:
            state, message = 'disabled', 'Rodinné SMS jsou vypnuté.'
        elif not expected:
            state, message = 'no_due', 'Dnes není splatná žádná rodinná SMS.'
        elif missing:
            state, message = 'waiting', 'Rodinné SMS čekají na plánovanou kontrolu od 9:00.'
        elif today_closed:
            state, message = 'closed', 'Dnešní upozornění jsou vyřízená; některá byla výslovně uzavřená bez potvrzeného doručení.'
        elif all(s == 'delivered' for s in today_records):
            state, message = 'delivered', 'Dnešní rodinné SMS mají potvrzené doručení.'
        else:
            state, message = 'sent', 'Dnešní rodinné SMS byly odeslány; doručení není u všech potvrzené.'
        attempts = [r['at'] for r in records.values()]
        return {**base, 'ok': True, 'state': state, 'message': message,
                # Older clients use missed_count as a live alarm. Archive has its own count.
                'active_problem_count': active, 'missed_count': 0, 'archive_count': missed,
                'expected_at': due.isoformat() if expected else None,
                'last_attempt_at': max(attempts, key=datetime.fromisoformat) if attempts else None,
                'today_expected_count': len(expected), 'today_sent_count': sum(s in ('sent', 'delivered') for s in today_records),
                'today_delivered_count': today_records.count('delivered'),
                'today_closed_count': today_closed,
                'pending_verifications': pending[:30],
                'issues': sorted(issues, key=lambda i: (not i['historical'], i['expected_at']), reverse=True)[:30],
                'issues_truncated': len(issues) > 30,
                'archive': sorted(archive, key=lambda i: i['expected_at'], reverse=True)[:30],
                'archive_truncated': len(archive) > 30}
    except Exception:
        return base
