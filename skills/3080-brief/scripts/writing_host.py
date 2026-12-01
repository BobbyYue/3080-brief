#!/usr/bin/env python3
"""Native-tool transport for the common controller; never imports hand-written PASS."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import uuid

import writing_execution as execution
import writing_lifecycle as lifecycle
import review_repair as repair


def prepare(run, packets, native_run=None):
    number, artifact, native_context = execution.prepare_dispatch(run, packets, native_run)
    requests, complete = [], {}
    with execution.task(run, True) as task:
        batch = task['batches'][str(number)]
        jobs = batch['jobs']
        for role, packet in packets.items():
            old = jobs.get(role)
            if old and old.get('status') == 'captured':
                execution.need(execution.ref(old['result']['path']) == old['result'], 'Captured result changed')
                complete[role] = old['result']['path']
        for role, packet in packets.items():
            if role in complete:
                continue
            required = execution.policy().get('dependencies', {}).get(role, [])
            if not set(required) <= set(complete):
                continue
            deps = {r: complete[r] for r in required}
            signature = execution.digest({'packet': execution.ref(packet),
                'dependencies': {r: execution.ref(p) for r, p in deps.items()}, 'native_context': native_context})
            old = jobs.get(role)
            execution.need(not old or old['signature'] == signature, 'Started host packet cannot change')
            if old and old.get('status') != 'not-launched':
                execution.need(old['transport'] == 'native-tools', 'Resume the original backend')
                job = old
            else:
                attempts = (old or {}).get('attempts', 0) + 1
                execution.need(attempts <= execution.policy()['max_technical_attempts'], 'Host technical attempts exhausted')
                attempt = uuid.uuid4().hex
                directory = Path(run).resolve() / 'execution' / ('round-' + str(number)) / (role + '-' + attempt)
                directory.mkdir(mode=0o700, parents=True)
                prompt = directory / 'prompt.txt'
                prompt.write_text(execution.review_prompt(packet, deps, run) +
                    '\n\nFor a large INITIAL result we recommend the hash-bound file receipt. Fill your own JSON at the fixed path ' +
                    str(directory / 'reviewer-return.json') + '. Use the field check above on that exact file. '
                    'Never change a verdict to satisfy a format check. Return only {"review_file":"reviewer-return.json",'
                    '"sha256":"<actual SHA-256 of those file bytes>"} instead of repeating the JSON. No other path '
                    'is accepted. With no file access, return the full JSON directly. Repair replies must be inline.',
                    encoding='utf-8')
                job = {'status': 'prepared', 'attempts': attempts, 'attempt_id': attempt,
                       'signature': signature, 'packet': execution.ref(packet), 'transport': 'native-tools',
                       'prompt': execution.ref(prompt), 'dependencies': {r: execution.ref(p) for r, p in deps.items()},
                       'native_context': native_context, 'adapter': execution.ref(Path(__file__).with_name('writing_host.js')),
                       'prepared_at': execution.now()}
                jobs[role] = job
            requests.append({'role': role, 'attempt_id': job['attempt_id'], 'status': job['status'],
                             'prompt': job['prompt']['path'], 'agent_id': job.get('agent_id'),
                             'spawn': execution.load(job['spawn']['path']) if job.get('spawn') else None})
    return {'round': number, 'requests': requests, 'results': complete,
            'complete': set(complete) == set(execution.policy()['roles'])}


def locate(task, request_id):
    found = [(number, role, job) for number, batch in task['batches'].items()
             for role, job in batch['jobs'].items() if job.get('attempt_id') == request_id]
    execution.need(len(found) == 1, 'Unknown or ambiguous host request')
    return found[0]


def claim(run, request_id):
    with execution.task(run, True) as task:
        _, _, job = locate(task, request_id)
        execution.need(job['status'] == 'prepared', 'Request was already launched; do not duplicate it')
        execution.need(execution.ref(job['prompt']['path']) == job['prompt'], 'Prepared prompt changed')
        job['status'] = 'launching'
    return {'status': 'launching'}


def started(run, request_id, spawn):
    with execution.task(run, True) as task:
        _, _, job = locate(task, request_id)
        execution.need(job['status'] == 'launching' and isinstance(spawn.get('agent_id'), str) and spawn['agent_id'], 'No actual native spawn return')
        execution.need(not any(j.get('agent_id') == spawn['agent_id'] for batch in task['batches'].values()
                               for j in batch['jobs'].values()), 'Native spawn reused a known reviewer')
        path = Path(job['prompt']['path']).parent / 'spawn.json'
        lifecycle.write_json(path, spawn, exclusive=True)
        job.update(status='started', agent_id=spawn['agent_id'], spawn=execution.ref(path), started_at=execution.now())
    return {'status': 'started'}


def launch_failed(run, request_id, error):
    with execution.task(run, True) as task:
        _, _, job = locate(task, request_id)
        execution.need(job['status'] == 'launching', 'Launch state changed')
        path = Path(job['prompt']['path']).parent / 'launch-error.json'
        lifecycle.write_json(path, error, exclusive=True)
        job.update(status='launch-uncertain', launch_error=execution.ref(path))
    return {'status': 'launch-uncertain', 'next': 'Inspect actual failure; confirm no agent was created before recover-launch'}


def recover_launch(run, request_id, confirmed_no_agent, reason):
    execution.need(confirmed_no_agent and isinstance(reason, str) and reason.strip(), 'Operator confirmation and reason are required')
    with execution.task(run, True) as task:
        _, _, job = locate(task, request_id)
        execution.need(job['status'] in {'launching', 'launch-uncertain'} and not job.get('agent_id'), 'Do not relaunch a known live reviewer')
        job.update(status='not-launched', recovery={'basis': 'operator-confirmed-no-agent', 'reason': reason, 'at': execution.now()})
    return {'status': 'not-launched', 'next': 'Resume after confirmed absence of any reviewer.'}


def get_job(run, request_id, status):
    with execution.task(run) as t:
        number, role, job = locate(t, request_id)
        execution.need(job['status'] == status, 'Unexpected request state; never repeat a consumed return')
        return int(number), role, job


def update(run, request_id, expected, **values):
    with execution.task(run, True) as t:
        _, _, job = locate(t, request_id)
        execution.need(job['status'] == expected, 'Native request state changed')
        job.update(values)


def store(job, filename, value):
    path = Path(job['prompt']['path']).parent / filename
    lifecycle.write_json(path, value, exclusive=True)
    return execution.ref(path)


def checked(item):
    path = Path(item['path']).resolve()
    data = path.read_bytes()
    execution.need(item == {'path': str(path), 'sha256': hashlib.sha256(data).hexdigest()},
                   'Original host collection evidence changed')
    return data.decode('utf-8')


def bindings(job):
    checked(job['packet'])
    for item in job['dependencies'].values():
        checked(item)
    return job['packet']['path'], {r: item['path'] for r, item in job['dependencies'].items()}, job.get('native_context')


def completed(raw, agent_id):
    status = raw['wait']['status'][agent_id]
    execution.need(not raw['wait'].get('timed_out') and isinstance(status, dict) and
                   isinstance(status.get('completed'), str), 'No completed return from the original reviewer')
    return status['completed']


def file_receipt(message):
    if 'review_file' not in message:
        return False
    execution.need(set(message) == {'review_file', 'sha256'} and message['review_file'] == 'reviewer-return.json'
                   and isinstance(message['sha256'], str) and len(message['sha256']) == 64,
                   'Invalid fixed-path native file receipt')
    return True


def freeze_file(directory, message):
    # No arbitrary paths, symlinks, special devices or hardlinked source files.
    fd = os.open(directory / 'reviewer-return.json', os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(stream.fileno())
        execution.need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= 8 * 1024 * 1024,
                       'Unsafe or oversized review file')
        data = stream.read(8 * 1024 * 1024 + 1)
    execution.need(len(data) <= 8 * 1024 * 1024 and hashlib.sha256(data).hexdigest() == message['sha256'],
                   'Reviewer file differs from the attested completion hash')
    snapshot = directory / 'initial-file-bytes.json'
    with snapshot.open('xb') as output:
        output.write(data)
    return execution.ref(snapshot)


def initial(captured, job):
    execution.need(captured['adapter'] == job['adapter'] and captured['spawn'] == job['spawn'] and
                   captured['context_id'] == captured['agent_id'] == job['agent_id'], 'Original native identity changed')
    checked(captured['adapter'])
    raw = json.loads(checked(captured['events']))
    execution.need(raw['spawn'] == json.loads(checked(job['spawn'])) and
                   raw['spawn']['agent_id'] == job['agent_id'], 'Original native launch changed')
    execution.need(raw['arguments'] == {'fork_context': False, 'message': checked(job['prompt'])},
                   'Host context boundary changed')
    text = completed(raw, job['agent_id'])
    execution.need(text == checked(captured['answer']), 'Original native completion changed')
    message = repair.parse(text)
    if file_receipt(message):
        item = captured['file_answer']
        execution.need(Path(item['path']) == Path(job['prompt']['path']).parent / 'initial-file-bytes.json' and
                       item['sha256'] == message['sha256'], 'Native completion and frozen file differ')
        return repair.parse(checked(item))
    execution.need('file_answer' not in captured, 'Unexpected native review file')
    return message


def repair_scope(run, role, job, captured, original):
    try:
        execution.assessed(run, original, captured, role, *bindings(job))
    except repair.InvalidReturn as exc:
        allowed = repair.fields(original, exc.structural)
        return {'arguments': {'target': job['agent_id'], 'message': repair.request(allowed)}, 'allowed': allowed}, exc
    raise ValueError('An already valid judgment cannot be reopened for repair')


def block(run, request_id, status, exc, job):
    update(run, request_id, status, status='blocked', failed_at=execution.now(), error=str(exc))
    return {'status': 'blocked', 'records': str(Path(job['prompt']['path']).parent),
            'next': 'Inspect original review and diagnostics; no new reviewer or acceptance.'}


def finish(run, request_id, raw):
    number, role, job = get_job(run, request_id, 'started')
    events = store(job, 'host-return.json', raw)
    directory = Path(job['prompt']['path']).parent
    try:
        text = completed(raw, job['agent_id'])
        answer = directory / 'answer.json'
        with answer.open('x', encoding='utf-8') as f:
            f.write(text)
        stderr = directory / 'stderr.txt'
        stderr.touch(exist_ok=False)
        captured = {'capture': 'fresh-native-tools', 'returncode': 0, 'context_id': job['agent_id'],
                    'agent_id': job['agent_id'], 'answer': execution.ref(answer), 'events': events,
                    'stderr': execution.ref(stderr), 'spawn': job['spawn'], 'adapter': job['adapter']}
        message = repair.parse(text)
        if file_receipt(message):
            captured['file_answer'] = freeze_file(directory, message)
        original = initial(captured, job)
        try:
            result = execution.commit_capture(run, number, role, request_id, captured, *bindings(job), original=original)
        except repair.InvalidReturn as exc:
            diagnostic = store(job, 'initial-diagnostics.json', {'structural': exc.structural, 'findings': exc.findings})
            update(run, request_id, 'started', initial_capture=captured, diagnostics=diagnostic, findings=exc.findings)
            allowed = repair.fields(original, exc.structural)
            request = {'arguments': {'target': job['agent_id'], 'message': repair.request(allowed)}, 'allowed': allowed}
            request_ref = store(job, 'repair-request.json', request)
            update(run, request_id, 'started', status='repair-required', repair_request=request_ref)
            return {'status': 'repair-required', 'request': request_ref['path'], 'paths': list(allowed)}
        return {'status': 'captured', 'result': result}
    except (OSError, KeyError, IndexError, ValueError, TypeError) as exc:
        return block(run, request_id, 'started', exc, job)


def claim_repair(run, request_id):
    _, _, job = get_job(run, request_id, 'repair-required')
    request = json.loads(checked(job['repair_request']))
    update(run, request_id, 'repair-required', status='repair-sending')
    return request['arguments']


def verify_send(request, sent):
    receipt = sent.get('send')
    execution.need(sent.get('arguments') == request['arguments'] and isinstance(receipt, dict) and
                   isinstance(receipt.get('submission_id'), str) and receipt['submission_id'],
                   'Repair has no same-context submission receipt')


def repair_sent(run, request_id, sent):
    _, _, job = get_job(run, request_id, 'repair-sending')
    sent_ref = store(job, 'repair-send.json', sent)
    try:
        verify_send(json.loads(checked(job['repair_request'])), sent)
        update(run, request_id, 'repair-sending', status='repair-sent', repair_send=sent_ref)
        return {'status': 'repair-sent'}
    except (ValueError, TypeError) as exc:
        return block(run, request_id, 'repair-sending', exc, job)


def verify_capture(captured, job, run=None, role=None):
    original = initial(captured, job)
    if 'repair' not in captured:
        return original
    refs = captured['repair']
    execution.need(set(refs) == {'diagnostics', 'request', 'send', 'reply'}, 'Incomplete repair trace')
    request, exc = repair_scope(run, role, job, captured, original)
    execution.need(json.loads(checked(refs['diagnostics'])) == {'structural': exc.structural, 'findings': exc.findings}
                   and json.loads(checked(refs['request'])) == request, 'Original repair scope cannot be reproduced')
    verify_send(request, json.loads(checked(refs['send'])))
    reply = json.loads(checked(refs['reply']))
    patch = repair.parse(completed(reply, job['agent_id']))
    return repair.apply(original, request['allowed'], patch)


def finish_repair(run, request_id, raw):
    number, role, job = get_job(run, request_id, 'repair-sent')
    reply = store(job, 'repair-return.json', raw)
    captured = dict(job['initial_capture'], repair={'request': job['repair_request'], 'send': job['repair_send'],
                                                   'reply': reply, 'diagnostics': job['diagnostics']})
    try:
        patched = verify_capture(captured, job, run, role)
        result = execution.commit_capture(run, number, role, request_id, captured, *bindings(job), original=patched)
        return {'status': 'captured', 'result': result}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        store(job, 'repair-diagnostics.json', {'error': str(exc), 'structural': getattr(exc, 'structural', []),
                                               'findings': getattr(exc, 'findings', [])})
        return block(run, request_id, 'repair-sent', exc, job)


def author(run):
    """Read the author's handoff even if an unrelated role never completed."""
    out = {}
    with execution.task(run) as state:
        for n, batch in state['batches'].items():
            roles = out[n] = {}
            for role, job in batch['jobs'].items():
                directory = Path(run) / 'execution' / ('round-' + n) / (role + '-' + job['attempt_id'])
                entry = roles[role] = {'status': job['status'], 'result': job.get('result'), 'findings': job.get('findings', []),
                                        'records': str(directory), 'diagnostics': job.get('diagnostics'), 'error': job.get('error')}
                if job.get('result'):
                    raw = json.loads(checked(job['result']))
                elif job.get('initial_capture'):
                    raw = initial(job['initial_capture'], job)
                elif job.get('failed_capture'):
                    text = checked(job['failed_capture']['answer'])
                    try:
                        raw = repair.parse(text)
                    except ValueError:
                        entry['error'] = 'CLI returned unparseable JSON; inspect retained raw answer. No replacement reviewer.'
                        continue
                else:
                    continue
                entry['review'] = {k: raw[k] for k in ('status', 'verdict', 'summary', 'issues', 'blocking_issues',
                                   'unsupported_claims', 'missing_coverage', 'required_fixes') if k in raw}
                checks = raw.get('checks')
                if isinstance(checks, list):
                    entry['review']['nonpassing_checks'] = [v for v in checks if isinstance(v, dict) and v.get('result') != 'PASS']
                elif isinstance(checks, dict):
                    entry['review']['nonpassing_checks'] = {k: v for k, v in checks.items()
                                                           if isinstance(v, dict) and v.get('status') != 'pass'}
    return out


def main():
    parser = argparse.ArgumentParser(description='Native tool bridge used by writing_host.js')
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('prepare'); p.add_argument('run'); p.add_argument('--packets', required=True); p.add_argument('--native-run')
    p = sub.add_parser('author'); p.add_argument('run')
    for name in ('claim', 'started', 'finish', 'launch-failed', 'claim-repair', 'repair-sent', 'finish-repair'):
        p = sub.add_parser(name); p.add_argument('run'); p.add_argument('--request', required=True)
    p = sub.add_parser('recover-launch'); p.add_argument('run'); p.add_argument('--request', required=True)
    p.add_argument('--confirmed-no-agent', action='store_true', required=True); p.add_argument('--reason', required=True)
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            result = prepare(args.run, execution.load(args.packets), args.native_run)
        elif args.command == 'author':
            result = author(args.run)
        elif args.command == 'claim-repair':
            result = claim_repair(args.run, args.request)
        elif args.command == 'repair-sent':
            result = repair_sent(args.run, args.request, json.load(sys.stdin))
        elif args.command == 'finish-repair':
            result = finish_repair(args.run, args.request, json.load(sys.stdin))
        elif args.command == 'claim':
            result = claim(args.run, args.request)
        elif args.command == 'started':
            result = started(args.run, args.request, json.load(sys.stdin))
        elif args.command == 'launch-failed':
            result = launch_failed(args.run, args.request, json.load(sys.stdin))
        elif args.command == 'recover-launch':
            result = recover_launch(args.run, args.request, args.confirmed_no_agent, args.reason)
        else:
            result = finish(args.run, args.request, json.load(sys.stdin))
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print('Host execution blocked; preserve raw returns and resume the same task.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
