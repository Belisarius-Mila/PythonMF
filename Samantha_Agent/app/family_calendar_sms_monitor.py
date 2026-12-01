"""Read-only evidence of expected calendar SMS outcomes; never call a transport."""
from __future__ import annotations

from datetime import datetime, timedelta

from app.family_calendar_sms import CalendarSMS, TZ, digest, policy


REASONS = {
    'not_attempted': 'Od plánovaného času uplynula hodina, ale chybí doklad pokusu.',
    'preflight_unavailable': 'Kontrola přístupu ke Zprávám selhala před odesláním. Ověřit oprávnění a dostupnost Zpráv v macOS.',
    'permission_denied': 'Systém odmítl přístup potřebný pro odeslání.',
    'not_sent': 'Zpráva prokazatelně nebyla odeslána.',
    'unknown': 'Výsledek není ověřený. Původní pokus se nesmí automaticky opakovat.',
    'sending': 'Záměr odeslání existuje, ale konečný výsledek není doložen. Neopakovat.',
    'failed': 'Zprávy zaznamenaly neúspěšné odeslání.',
}


def inspect_calendar_sms(service: CalendarSMS | None = None) -> dict:
    service = service or CalendarSMS()
    now = service._now()
    base = {'ok': False, 'read_only': True, 'transport_called': False,
            'writes_performed': False, 'checked_at': now.isoformat(),
            'task': 'Rodinný kalendář — SMS', 'coverage': 'Rodinné SMS; ostatní automatizace tento přehled neověřuje.',
            'state': 'unverified', 'message': 'Výsledek rodinných SMS se nepodařilo ověřit.',
            'active_problem_count': 0, 'missed_count': 0, 'archive_count': 0,
            'issues': [], 'archive': []}
    try:
        if not service.config_path.exists():
            return {**base, 'ok': True, 'state': 'not_configured', 'message': 'Rodinné SMS nejsou nastavené.'}
        config = service._config()
        records = {key: r for key, r in service._ledger()['records'].items()
                   if r['kind'] == 'event' and r['policy'] == digest(policy(config))}
        expected = {digest([config['recipient_id'], e.event_key]) for e in service._events(now)} if config['enabled'] else set()
        due = now.replace(hour=9, minute=0, second=0, microsecond=0)
        issues, archive = [], []
        today_records = []
        for key, record in records.items():
            at = datetime.fromisoformat(record['at']).astimezone(TZ)
            if at > now:
                raise ValueError('Future receipt')
            state = record['state']
            if key in expected:
                today_records.append(state)
            if state not in ('not_sent', 'failed', 'sending', 'unknown'):
                continue
            missed = at.date() < now.date() and state in ('not_sent', 'failed')
            reason = record.get('failure_code')
            if reason not in REASONS:
                reason = 'preflight_unavailable' if state == 'not_sent' and 'anchor' not in record else state
            (archive if missed else issues).append({'state': 'missed' if missed else state, 'reason': REASONS[reason],
                           'expected_at': at.replace(hour=9, minute=0, second=0, microsecond=0).isoformat(),
                           'last_attempt_at': at.isoformat(), 'attempt_count': record['attempt'],
                           'historical': missed})
        missing = expected - records.keys()
        if now >= due + timedelta(hours=1):
            issues.extend({'state': 'not_attempted', 'reason': REASONS['not_attempted'],
                           'expected_at': due.isoformat(), 'last_attempt_at': None,
                           'attempt_count': 0, 'historical': False} for _ in missing)
        active = len(issues)
        missed = len(archive)
        if active:
            state, message = 'attention', f'Rodinné SMS: nevyřešené výsledky ({active}). Je potřeba kontrola.'
        elif not config['enabled']:
            state, message = 'disabled', 'Rodinné SMS jsou vypnuté.'
        elif not expected:
            state, message = 'no_due', 'Dnes není splatná žádná rodinná SMS.'
        elif missing:
            state, message = 'waiting', 'Rodinné SMS čekají na plánovanou kontrolu od 9:00.'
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
                'issues': sorted(issues, key=lambda i: (not i['historical'], i['expected_at']), reverse=True)[:30],
                'issues_truncated': len(issues) > 30,
                'archive': sorted(archive, key=lambda i: i['expected_at'], reverse=True)[:30],
                'archive_truncated': len(archive) > 30}
    except Exception:
        return base
