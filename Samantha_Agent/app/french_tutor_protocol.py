"""Shared classroom validation, without storage or model side effects."""
import json
from uuid import UUID


class TutorError(ValueError):
    status = 400


class TutorConflict(TutorError):
    status = 409


def identifier(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError()
    except (ValueError, AttributeError) as exc:
        raise TutorError('Neplatné ID požadavku nebo lekce.') from exc
    return value


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
