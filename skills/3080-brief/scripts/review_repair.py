"""Apply a single reviewer-authored patch to its original raw JSON, never a replacement review."""
import copy
import json
import re


class InvalidReturn(ValueError):
    def __init__(self, structural, findings=()):
        self.structural = list(structural)
        self.findings = list(findings)
        super().__init__('Native return has malformed fields or invalid evidence')


def parse(text):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate JSON key in review transport')
            result[key] = value
        return result
    def invalid(value):
        raise ValueError('Invalid JSON number')
    value = json.loads(text, object_pairs_hook=unique, parse_constant=invalid)
    if not isinstance(value, dict):
        raise ValueError('Review transport requires a JSON object')
    return value


def tokens(path):
    if not isinstance(path, str) or not path.startswith('/') or re.search(r'~(?![01])', path):
        raise ValueError('Invalid repair field pointer')
    return [part.replace('~1', '/').replace('~0', '~') for part in path[1:].split('/')]


def slot(body, path, tail=False):
    parts = tokens(path)
    cursor = body
    for index, key in enumerate(parts):
        if isinstance(cursor, list):
            if not re.fullmatch('0|[1-9][0-9]*', key) or (int(key) >= len(cursor) and
                    (index + 1 != len(parts) or (not tail and int(key) > len(cursor)))):
                raise ValueError('Repair cannot renumber or skip list entries')
            key = int(key)
        elif not isinstance(cursor, dict):
            raise ValueError('Repair field has no object parent')
        if index + 1 == len(parts):
            return cursor, key
        if isinstance(cursor, dict) and key not in cursor:
            raise ValueError('Repair field parent is missing')
        cursor = cursor[key]


# Existing judgments and free text are immutable even if a validator names their
# ancestor. Only a known mechanical leaf or an empty/missing field can be filled.
MECHANICAL = {'version', 'schema_version', 'context_ref', 'context_start', 'quote',
              'source_quote', 'reader_quote', 'artifact_quote', 'candidate_quote',
              'without', 'context', 'packet_sha256', 'artifact_sha256', 'text_sha256',
              'source_sha256', 'artifact_binding', 'contract_id', 'batch_id', 'round',
              'artifact_set_id', 'review_round', 'surface_id', 'surface_sha256'}
HOST_FIELDS = {'reviewer', 'reviewer_id', 'reader_id', 'agent_id', 'session_id', 'response_sha256',
               'manifest_sha256', 'context_id'}
ARRAY_FIELDS = {'issues', 'blocking_issues', 'required_fixes', 'missing_coverage', 'unsupported_claims',
                'findings', 'remaining_questions', 'answer_responses'}
ENUM_FIELDS = {'status', 'verdict', 'result', 'decision', 'function', 'severity'}


def enum_choices(path, old):
    if not isinstance(old, str):
        return ()
    if re.fullmatch(r'/reader_value/checks/[^/]+/action', path) and old == 'preserve':
        return ('keep',)
    if re.fullmatch(r'/reader_value/checks/expression/direct_expression/comparisons/(0|[1-9][0-9]*)/function', path):
        from direct_expression import FUNCTIONS
        return sorted(FUNCTIONS) if old not in FUNCTIONS else ()
    if re.fullmatch(r'/reader_value/checks/expression/scan_reading/cues/(0|[1-9][0-9]*)/kind', path):
        from scan_reading import KINDS
        return sorted(KINDS) if old not in KINDS else ()
    return ()


def writable(body, path):
    parent, key = slot(body, path, tail=True)
    if any(part in HOST_FIELDS for part in tokens(path)):
        return False
    if (isinstance(parent, dict) and key not in parent) or (isinstance(parent, list) and key >= len(parent)):
        return True
    old = parent[key]
    if old is None or old == '' or old == {} or old == []:
        return True
    if key in ARRAY_FIELDS and not isinstance(old, list):
        return True
    if enum_choices(path, old):
        return True
    if key in ENUM_FIELDS and old == 'pending':
        return True
    return key in MECHANICAL and isinstance(old, (str, int)) and not isinstance(old, bool)


def fields(body, faults):
    allowed = {}
    tails = {}
    for fault in faults:
        path = fault['path']
        if not path or not writable(body, path):
            raise ValueError('No safe patch for this fault; original judgment retained')
        allowed.setdefault(path, []).append(fault['message'])
        parent, key = slot(body, path, tail=True)
        if isinstance(parent, list) and key >= len(parent):
            tails.setdefault(id(parent), (len(parent), set()))[1].add(key)
        elif isinstance(parent, dict) and key in parent:
            choices = enum_choices(path, parent[key])
            if choices:
                allowed[path].append('Allowed values for this invalid encoding: ' + ', '.join(choices))
    if any(sorted(keys) != list(range(start, start + len(keys))) for start, keys in tails.values()):
        raise ValueError('Requested list repairs must extend the original list without gaps')
    if not allowed or any(a != b and b.startswith(a + '/') for a in allowed for b in allowed):
        raise ValueError('Empty or overlapping repair scopes')
    return allowed


def apply(body, allowed, response):
    if set(response) != {'patch'} or not isinstance(response['patch'], list):
        raise ValueError('Return only the requested field patch')
    result = copy.deepcopy(body)
    seen = set()
    for entry in response['patch']:
        if not isinstance(entry, dict) or set(entry) != {'path', 'value'}:
            raise ValueError('Malformed patch entry')
        path = entry['path']
        if not isinstance(path, str) or path not in allowed or path in seen or not writable(body, path):
            raise ValueError('Patch changed a frozen or unrequested field')
        parent, key = slot(result, path)
        value = entry['value']
        if isinstance(parent, dict) and key in parent:
            choices = enum_choices(path, parent[key])
            if choices and value not in choices:
                raise ValueError('Invalid enum repair would change the original meaning')
        if isinstance(parent, dict) and key in ARRAY_FIELDS and key in parent and parent[key] not in (None, '', {}, []):
            if not isinstance(value, list) or not value or json.dumps(value[0],sort_keys=True) != json.dumps(parent[key],sort_keys=True):
                raise ValueError('Type repair must retain the exact original content as the first item')
        if isinstance(parent, list) and key == len(parent):
            parent.append(value)
        else:
            parent[key] = value
        seen.add(path)
    if seen != set(allowed):
        raise ValueError('Patch must address exactly the requested fields')
    return result


def request(allowed):
    return ('Continue your OWN isolated review of the SAME candidate. Only correct these missing or invalid '
            'fields. Preserve all judgments, issues, reasons and other original fields. Do not re-review, '
            'upgrade a verdict, or return a full review. Return only {"patch":[{"path":"/field","value":...}]} '
            'with exactly one entry per listed JSON pointer. If a faithful correction is impossible, stop.\n' +
            json.dumps(allowed, ensure_ascii=False, sort_keys=True))
