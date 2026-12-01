"""Bound expression comparisons; signals require judgment, never automatic rewriting."""
from __future__ import annotations

import argparse
import hashlib
from review_evidence import Diagnostic, below
import defensive_expression
import json
from pathlib import Path
import re

VERSION = 2
MOVES = {'direct', 'correction', 'comparison', 'instruction'}
PLACEMENTS = {'claim-adjacent', 'section-once', 'method-note'}
FUNCTIONS = {'claim', 'scope', 'correction', 'refusal', 'prohibition', 'negative-finding', 'quotation', 'comparison'}
SIGNALS = {
    'contrast': r'不是[^。！？\n]{0,160}而是|并非[^。！？\n]{0,160}而是|\bnot\b[^.!?\n]{0,160}\bbut\b',
    'restriction': r'不能|不按|不应|不要|不宜|\b(?:cannot|can[\x27’]t|must not|should not|do not)\b',
    'qualification': r'不是|并非|不代表|不等于|不意味着|不说明|尚未|未发现|没有证据|\b(?:does not|do not|is not|are not|not yet|no evidence)\b',
}
GUIDANCE = (
    'Compare the current wording with a faithful direct alternative, not only deletion. '
    'Keep facts, scope, uncertainty, source attribution, refusals, prohibitions and negative findings. '
    'A useful distinction does not require a corrective sentence. State what is known and its applicable scope first; '
    'keep a correction when the reader actually needs that correction. In each comparison explain protected_meaning, '
    'reader_gain, and prior_context (where this distinction is already explained, or why it is new). '
    'If the direct alternative is better, decision=revise and repair the draft; never approve the unchanged candidate. '
    'Use alternative_kind=original-required only for an identified refusal, prohibition, negative finding, quotation, '
    'or real correction/comparison whose force or accuracy would change; explain why. Otherwise provide an actual alternative. '
    'Review clusters across the whole text: repeated cautionary headings, labels and caveats can be tiring even when each '
    'has a local use. Counts route attention, not quality thresholds. Record concrete reading effort and existing context, '
    'not a hypothetical generic risk of misunderstanding. A clear necessary negative may pass. The opening quote must '
    'come from the actual opening; explain the information it gives before any correction. Keep records private. '
    'Read each paragraph for repeated limits, even with zero cues; report this in whole_text.reading_effect. '
    'Complete limit_paragraphs for every seeded paragraph; append missed ones with their exact paragraph and start. '
    'For each group use {decision:keep|revise, kept:[{quote,role}], cuts:[{quote}], reason}. '
    'Quote each distinct limit and what deleting it loses. For a repeat cite one surviving boundary and the smallest '
    'independently removable clause(s); reread the join and explain why evidence, conditions and action survive. '
    'Group one shared meaning once. For a non-unique quote include at (zero-based offset inside paragraph). '
    'A real repeat is an author revision, not a reviewer field repair. Opening, picture and question table must each '
    'stand alone. Never use a limit in another entry as deletion evidence. Use prepare/check; no extra review round.'
)


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def meaningful(value):
    return (isinstance(value, str) and bool(value.strip()) and
            value.strip().casefold() not in {'pass', 'ok', 'none', 'n/a', '通过', '无', '已检查'})


def member(value, choices):
    return isinstance(value, str) and value in choices


def plan_errors(record, answers):
    if not isinstance(record, dict):
        return ['expression_plan is required before drafting']
    errors = []
    ids = {a['id'] for a in answers if isinstance(a, dict) and isinstance(a.get('id'), str)}
    lead = record.get('lead_answer_ids')
    if (not isinstance(lead, list) or not lead or any(not isinstance(i, str) for i in lead)
            or any(i not in ids for i in lead) or len(lead) != len(set(lead))):
        errors.append('expression_plan lead_answer_ids must reference existing reader answers')
    if not member(record.get('opening_move'), MOVES) or not meaningful(record.get('opening_reason')):
        errors.append('expression_plan requires an opening move and reader-specific reason')
    boundaries = record.get('essential_boundaries')
    if not isinstance(boundaries, list):
        return errors + ['expression_plan essential_boundaries must be an array, empty when none are needed']
    seen = set()
    for boundary in boundaries:
        if not isinstance(boundary, dict):
            errors.append('expression_plan boundary must be an object'); continue
        aid = boundary.get('answer_id')
        if not isinstance(aid, str) or aid not in ids or aid in seen:
            errors.append('expression_plan boundary must reference a unique existing reader answer')
        else:
            seen.add(aid)
        if not meaningful(boundary.get('reason')) or not member(boundary.get('placement'), PLACEMENTS):
            errors.append('expression_plan boundary requires a concrete reader risk and placement')
    return errors


def probes(text):
    # Group identical statements, retaining every occurrence for cumulative review.
    groups = {}
    for match in re.finditer(r'.+?(?:[。！？!?]|\.(?=\s|$)|\n|$)', text, re.S):
        raw = match.group()
        quote = raw.strip()
        kinds = [kind for kind, pattern in SIGNALS.items() if re.search(pattern, quote, re.I)]
        if not kinds:
            continue
        offset = match.start() + len(raw) - len(raw.lstrip())
        if quote not in groups:
            groups[quote] = {'id': sha(quote)[:16], 'quote': quote, 'signals': kinds, 'occurrences': []}
        groups[quote]['occurrences'].append(offset)
    return list(groups.values())


def clusters(items):
    result = []
    for family in SIGNALS:
        members = [p for p in items if family in p['signals']]
        if sum(len(p['occurrences']) for p in members) >= 2:
            result.append({'family': family, 'item_ids': [p['id'] for p in members]})
    return result


LIMIT_CUE = re.compile(defensive_expression.PATTERN.pattern +
    r'|仅限|仅适用|只适用|仅覆盖|不涉及|不宜|不要|不应|不按|\bonly appl(?:y|ies) to\b|\blimited to\b', re.I)


def limit_units(text):
    """Bound offsets on the reading surface, separating table cells as well as paragraphs."""
    for line in re.finditer(r'[^\r\n]+', text):
        raw = line.group()
        separators = r'(?<!\\)\||\t' if raw.lstrip().startswith('|') else r'\t'
        start = 0
        for end in [*(m.start() for m in re.finditer(separators, raw)), len(raw)]:
            part = raw[start:end]
            if part.strip():
                yield line.start() + start + len(part) - len(part.lstrip()), part.strip()
            start = end + 1


def limit_template(text):
    return [dict(start=k, paragraph=p, groups=[]) for k, p in limit_units(text)
            if len(list(LIMIT_CUE.finditer(p))) >= 2]


def limit_reason(value):
    return meaningful(value) and value.strip().casefold() not in {'pending', 'unassessed', '待确认', '待定'}


def local_span(anchor, paragraph):
    if not isinstance(anchor, dict):
        return None
    quote = anchor.get('quote')
    if not isinstance(quote, str) or not any(c.isalnum() for c in LIMIT_CUE.sub('', quote)):
        return None
    at = anchor.get('at', paragraph.find(quote) if paragraph.count(quote) == 1 else None)
    if type(at) is int and at >= 0 and paragraph.startswith(quote, at):
        return at, at + len(quote)
    return None


def limit_errors(rows, text):
    root = '/whole_text/limit_paragraphs'
    if not isinstance(rows, list):
        return [Diagnostic('direct_expression missing paragraph limit review', root)]
    units = dict(limit_units(text))
    required = {k for k, para in units.items() if len(list(LIMIT_CUE.finditer(para))) >= 2}
    seen, errors = set(), []
    for i, row in enumerate(rows):
        path = root + '/' + str(i)
        start = row.get('start') if isinstance(row, dict) else None
        if type(start) is not int or start not in units or row.get('paragraph') != units[start] or start in seen:
            errors.append(Diagnostic('direct_expression duplicate or unbound paragraph', path))
            continue
        seen.add(start)
        para, spans = units[start], []
        groups = row.get('groups')
        if not isinstance(groups, list) or not groups:
            errors.append(Diagnostic('direct_expression paragraph needs actual limit judgments', path+'/groups'))
            continue
        for j, group in enumerate(groups):
            gp = f'{path}/groups/{j}'
            if not isinstance(group, dict):
                errors.append(Diagnostic('direct_expression expected a limit group', gp))
                continue
            decision, kept, cuts = (group.get(k) for k in ('decision', 'kept', 'cuts'))
            if decision not in ('keep', 'revise'):
                errors.append(Diagnostic('direct_expression unresolved limit judgment', gp+'/decision'))
            if not limit_reason(group.get('reason')):
                errors.append(Diagnostic('direct_expression explain the deletion comparison', gp+'/reason'))
            if not isinstance(kept, list) or not kept or (decision == 'revise' and len(kept) != 1):
                errors.append(Diagnostic('direct_expression identify the surviving boundary', gp+'/kept'))
                continue
            if not isinstance(cuts, list) or (decision == 'revise') != bool(cuts):
                errors.append(Diagnostic('direct_expression revise needs exact cuts; keep has none', gp+'/cuts'))
                continue
            for field, anchors in [('kept', kept), ('cuts', cuts)]:
                for n, anchor in enumerate(anchors):
                    ap = f'{gp}/{field}/{n}'
                    span = local_span(anchor, para)
                    if span is None or any(a < span[1] and span[0] < b for a, b in spans):
                        errors.append(Diagnostic('direct_expression unbound, ambiguous or overlapping clause', ap))
                    else:
                        spans.append(span)
                    if field == 'kept' and not limit_reason(anchor.get('role') if isinstance(anchor, dict) else None):
                        errors.append(Diagnostic('direct_expression explain what losing this clause changes', ap+'/role'))
            if decision == 'revise':
                errors.append(Diagnostic('direct_expression repeated limit: return the cited cut and surviving boundary to the author',
                                         gp+'/decision', True))
        hits = list(LIMIT_CUE.finditer(para))
        # Adjacent nested operators can qualify just one claim ("未必不能延期").
        compound = len(hits) >= 2 and all(not para[a.end():b.start()].strip() for a, b in zip(hits, hits[1:]))
        if (len(spans) < 2 and not compound) or any(
                not any(a <= m.start() and m.end() <= b for a, b in spans) for m in hits):
            errors.append(Diagnostic('direct_expression compare distinct anchored clauses and account for every located limit',
                                     path+'/groups'))
    if required - seen:
        errors.append(Diagnostic('direct_expression located paragraph lacks a limit review', root))
    return errors


def template(text, stage='after'):
    if stage not in {'during', 'after'}:
        raise ValueError('expression stage must be during or after')
    items = probes(text)
    return {'version': VERSION, 'text_sha256': sha(text), 'stage': stage,
            'opening': {'quote': '', 'reader_gain': '', 'decision': 'pending'},
            'comparisons': [dict(p, function='', alternative='', alternative_kind='rewrite',
                                 protected_meaning='', reader_gain='', prior_context='', reason='', decision='pending') for p in items],
            'whole_text': {'decision': 'pending', 'reading_effect': '',
                           'limit_paragraphs': limit_template(text),
                           'clusters': [dict(c, reading_effect='', reason='', decision='pending') for c in clusters(items)]}}


def validate(record, text, stage='after'):
    if not isinstance(record, dict):
        return ['direct_expression missing review']
    errors = []
    if type(record.get('version')) is not int or record.get('version') != VERSION:
        errors.append('direct_expression stale version')
    if record.get('text_sha256') != sha(text) or record.get('stage') != stage:
        errors.append('direct_expression stale text or wrong stage')
    opening = record.get('opening')
    first = '\n'.join(line for line in text.splitlines() if line.strip())[:800]
    if not isinstance(opening, dict):
        errors.append('direct_expression missing opening review')
    else:
        if not isinstance(opening.get('quote'), str) or not opening['quote'].strip() or opening['quote'] not in first:
            errors.append(Diagnostic('direct_expression opening quote must be in the actual opening','/opening/quote',False))
        if not meaningful(opening.get('reader_gain')):
            errors.append(Diagnostic('direct_expression opening needs concrete reader gain','/opening/reader_gain',False))
        errors.extend(below('/opening',decision_errors(opening.get('decision'))))
    expected = {p['id']: p for p in probes(text)}
    items = record.get('comparisons')
    if not isinstance(items, list):
        return errors + ['direct_expression comparisons must be an array']
    seen = set()
    for index,item in enumerate(items):
        p=f'/comparisons/{index}'
        if not isinstance(item, dict):
            errors.append('direct_expression comparison must be an object'); continue
        identity = item.get('id')
        if not isinstance(identity, str) or identity in seen:
            errors.append('direct_expression duplicate or invalid comparison'); continue
        seen.add(identity)
        detected = expected.get(identity)
        if detected:
            occurrences = item.get('occurrences')
            if (not isinstance(occurrences, list) or any(type(n) is not int or n < 0 for n in occurrences)
                    or any(item.get(key) != detected[key] for key in ('quote', 'signals', 'occurrences'))):
                errors.append('direct_expression detected statement or occurrences changed')
        elif not isinstance(item.get('quote'), str) or not item['quote'].strip() or item['quote'] not in text:
            errors.append(Diagnostic('direct_expression manual comparison quote is not anchored',p+'/quote',False))
        for field in ('alternative', 'protected_meaning', 'reader_gain', 'prior_context', 'reason'):
            if not meaningful(item.get(field)):
                errors.append(Diagnostic('direct_expression comparison missing ' + field,p+'/'+field,False))
        if not member(item.get('function'), FUNCTIONS):
            errors.append(Diagnostic('direct_expression comparison must identify the statement function',p+'/function',False))
        kind = item.get('alternative_kind')
        if kind == 'rewrite':
            if item.get('alternative') == item.get('quote'):
                errors.append('direct_expression unchanged wording needs a protected original-required reason')
        elif kind == 'original-required':
            if not member(item.get('function'), {'refusal', 'prohibition', 'negative-finding', 'quotation', 'correction', 'comparison'}):
                errors.append('direct_expression original-required lacks a protected function')
            if item.get('alternative') != item.get('quote'):
                errors.append('direct_expression original-required must retain the exact original')
        else:
            errors.append(Diagnostic('direct_expression invalid alternative_kind',p+'/alternative_kind',False))
        errors.extend(below(p,decision_errors(item.get('decision'))))
    if set(expected) - seen:
        errors.append('direct_expression detected statement lacks direct comparison')
    whole = record.get('whole_text')
    if not isinstance(whole, dict):
        return errors + ['direct_expression missing whole-text review']
    if not limit_reason(whole.get('reading_effect')):
        errors.append(Diagnostic('direct_expression whole-text review requires cumulative reader effect','/whole_text/reading_effect',False))
    errors.extend(below('/whole_text',decision_errors(whole.get('decision'))))
    errors.extend(limit_errors(whole.get('limit_paragraphs'), text))
    expected_clusters = {c['family']: c['item_ids'] for c in clusters(list(expected.values()))}
    actual = whole.get('clusters')
    if not isinstance(actual, list):
        return errors + ['direct_expression clusters must be an array']
    covered = set()
    for index,cluster in enumerate(actual):
        p=f'/whole_text/clusters/{index}'
        if not isinstance(cluster, dict):
            errors.append('direct_expression cluster must be an object'); continue
        family = cluster.get('family')
        if not isinstance(family, str) or family in covered or family not in expected_clusters:
            errors.append('direct_expression invalid or duplicate cluster'); continue
        covered.add(family)
        if cluster.get('item_ids') != expected_clusters[family]:
            errors.append('direct_expression cluster omitted occurrences')
        if not meaningful(cluster.get('reading_effect')) or not meaningful(cluster.get('reason')):
            errors.append('direct_expression cluster needs cumulative effect and reason')
        errors.extend(below(p,decision_errors(cluster.get('decision'))))
    if covered != set(expected_clusters):
        errors.append('direct_expression repeated family lacks whole-text review')
    return errors


def decision_errors(decision):
    if not member(decision, {'keep', 'revise'}):
        return [Diagnostic('direct_expression missing decision','/decision')]
    return [Diagnostic('direct_expression unresolved reader effort','/decision',True)] if decision == 'revise' else []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['prepare', 'check'])
    parser.add_argument('--text', required=True, help='Exact visible UTF-8 text, not HTML markup')
    parser.add_argument('--stage', choices=['during', 'after'], default='after')
    parser.add_argument('--output', required=True, help='Review JSON path')
    args = parser.parse_args()
    text = Path(args.text).read_text(encoding='utf-8')
    if args.mode == 'prepare':
        with Path(args.output).open('x', encoding='utf-8') as handle:
            json.dump(template(text, args.stage), handle, ensure_ascii=False, indent=2)
        print(json.dumps({'status': 'pending', 'guidance': GUIDANCE}, ensure_ascii=False))
    else:
        errors = validate(json.loads(Path(args.output).read_text(encoding='utf-8')), text, args.stage)
        print(json.dumps({'status': 'blocked' if errors else 'record-checks-satisfied', 'errors': errors}, ensure_ascii=False))
        if errors:
            raise SystemExit(1)


if __name__ == '__main__':
    main()
