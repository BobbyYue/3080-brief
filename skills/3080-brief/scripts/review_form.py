"""Prepare a role's own worksheet and check field encoding; never issue or submit a review."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import review_wire


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def form(path):
    raw = Path(path).read_text(encoding='utf-8')
    if raw.lstrip().startswith('{'):
        p = json.loads(raw)
        role = p['dimension']
        out = {'dimension': role, 'status': '', 'summary': '', 'checks': {
            k: {'status': '', 'evidence': ''} for k in p['required_checks']}, 'issues': []}
        if 'reader_value_template' in p:
            out['reader_value'] = p['reader_value_template']
        if role == 'no-context':
            out['reader_understanding'] = dict.fromkeys(('object','main_conclusion','evidence','meaning','action'), '')
            if 'attribution_template' in p:
                out['reader_understanding']['attribution_replay'] = p['attribution_template']
            ap = p.get('answer_packet', {})
            out['answer_responses'] = [{'surface_id':ap.get('surface_id',''),
                'surface_sha256':ap.get('surface',{}).get('sha256',''),
                'findings':[], 'remaining_questions':[]}]
        if role == 'source-reliability':
            import reader_answers
            plan = reader_answers.verify_manifest(read(p['answer_manifest']))
            evaluation = {'plan_source_coverage':'', 'source_coverage_evidence':'', 'source_fidelity':'',
                          'answers':[], 'questions':[]}
            if plan.get('depth'):
                evaluation['depth_fit'] = {'mode':plan['depth']['mode'],'status':'','reason':'','source_quote':'','reader_quote':''}
            for answer in plan['answers']:
                for sid in answer['required_on']:
                    evaluation['answers'].append({'answer_id':answer['id'],'surface_id':sid,
                        'status':'','reader_quote':'','rationale':'','judgment':{
                        'question_fit':'','answer_fit':'','support_fit':'','form':'',
                        'inference':None,'candidate_quote':'','source_quote':'','bridge':'','rationale':'','repair':''}})
            out['answer_evaluation'] = evaluation
        return out
    start = raw.rindex('## Required Output')
    example = re.search(r'^```json\s*\n(.*?)\n```', raw[start:], re.S | re.M)
    if not example:
        raise ValueError('Missing native response form in packet')
    out = json.loads(example.group(1))
    gates = raw.split('## Role-Specific PASS Gates\n', 1)[1].split('\n## ', 1)[0] if '## Role-Specific PASS Gates\n' in raw else ''
    out.update(verdict='', checks=[{'name':line[2:], 'result':'', 'reason':''}
                                  for line in gates.splitlines() if line.startswith('- ')])
    native = review_wire.read_packet(path)
    if 'reader_value_template' in native:
        out['reader_value'] = native['reader_value_template']
    if '## Body Completion Evidence' in raw[start:]:
        blocks = re.findall(r'^```json\s*\n(.*?)\n```', raw.split('## Body Completion Evidence')[-1], re.S | re.M)
        candidates = [v for v in map(json.loads, blocks) if isinstance(v,dict) and 'scope_check' in v and 'requirements' in v]
        if len(candidates) != 1:
            raise ValueError('Missing or ambiguous body-completion form')
        out['body_completion'] = candidates[0]
    return out


def check(packet, reply, run):
    import writing_execution as e
    import review_repair
    packet = Path(packet).resolve()
    with e.task(run) as task:
        matches = [(r, p, s['owner']) for s in task.get('packet_sets', [])
                   for r,p in s['packets'].items() if p == e.ref(packet)]
        if not matches:
            raise ValueError('Packet is not registered for this run')
        role, _, owner = matches[-1]
        if e.ref(owner['path']) != owner:
            raise ValueError('Registered owner changed')
        batch = task['batches'][str(max(map(int, task['batches'])))]
        job = batch['jobs'].get(role)
        if not job or job['packet'] != e.ref(packet):
            raise ValueError('Packet is not the current review assignment')
        deps = {r: v['path'] for r,v in job.get('dependencies', {}).items()}
    raw = review_repair.parse(Path(reply).read_text(encoding='utf-8'))
    body = e._stamp_identity(raw, 'field-preflight', role, packet, deps)
    try:
        e.validate_native_return(run, body, role, packet, deps)
    except review_repair.InvalidReturn as exc:
        return {'field_check':'needs-correction', 'fields':exc.structural}
    return {'field_check':'ready-to-submit', 'review_received':False,
            'sha256':hashlib.sha256(Path(reply).read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='mode',required=True)
    make = sub.add_parser('template'); make.add_argument('packet'); make.add_argument('--out')
    inspect = sub.add_parser('check'); inspect.add_argument('packet'); inspect.add_argument('reply')
    inspect.add_argument('--run',required=True)
    args = parser.parse_args()
    try:
        result = form(args.packet) if args.mode == 'template' else check(args.packet,args.reply,args.run)
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if getattr(args,'out',None):
            with open(args.out, 'x', encoding='utf-8') as f: f.write(text+'\n')
        else:
            print(text)
        return int(result.get('field_check') == 'needs-correction')
    except (ValueError,TypeError,OSError,KeyError,IndexError) as exc:
        print(str(exc),file=sys.stderr); return 2


if __name__ == '__main__':
    raise SystemExit(main())
