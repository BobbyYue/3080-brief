"""Offline transport tests. Synthetic receipts exercise the protocol, not writing quality."""
from contextlib import contextmanager
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import review_repair as repair
import writing_execution as e
import writing_host as host
import writing_lifecycle as lifecycle


class Transport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run = Path(tmp.name).resolve()
        self.packet = self.run / 'packet.json'
        self.packet.write_text('{"role":"reader"}')
        self.owner = self.run / 'owner.json'
        self.owner.write_text('{}')
        self.prompt = self.run / 'prompt.txt'
        self.prompt.write_text('Synthetic isolated input.')
        self.role = 'reader'
        self.attempt = 'attempt'
        self.agent = 'isolated-id'
        self.job = {'status':'prepared','transport':'native-tools','attempt_id':self.attempt,
                    'prompt':e.ref(self.prompt), 'packet':e.ref(self.packet),'dependencies':{},
                    'adapter':e.ref(ROOT / 'scripts/writing_host.js')}
        self.state = {'mode':'independent','packet_sets':[{'owner':e.ref(self.owner),'packets':{'reader':e.ref(self.packet)}}],
                      'batches':{'1':{'number':1,'artifact_sha256':'same','jobs':{'reader': self.job}}}}
        @contextmanager
        def task(*args, **kw):
            yield self.state
        self.use(patch.object(e,'task',task))
        self.use(patch.object(e,'policy',return_value={'skill':'3080-brief','roles':['reader']}))
        def diagnose(body, packet, owner, deps):
            structural = [] if body.get('quote') == 'exact anchor' else [{'path':'/quote','message':'Supply the exact native anchor'}]
            findings = ['Synthetic unresolved reading problem'] if body['blocking_issues'] else []
            return {'structural':structural,'findings':findings}
        self.use(patch.dict(sys.modules, {'native_review_transport':types.SimpleNamespace(diagnose=diagnose)}))
        self.review = {'reviewer_role':'reader','verdict':'FAIL','checks':[{'result':'FAIL','reason':'A real reason in this fixture.'}],
                       'unsupported_claims':[],'blocking_issues':['Synthetic unresolved reading problem'],'missing_coverage':[],
                       'required_fixes':['Correct the example.'],'quote':'misquoted anchor'}
        host.claim(self.run, self.attempt)
        self.spawn = {'agent_id':self.agent}
        host.started(self.run, self.attempt, self.spawn)

    def use(self, ctx):
        ctx.start()
        self.addCleanup(ctx.stop)

    def first(self, value=None):
        return host.finish(self.run,self.attempt,{'arguments':{'fork_context':False,'message':self.prompt.read_text()},
                           'spawn':self.spawn,**self.wait(self.review if value is None else value)})

    def wait(self, value, target=None):
        text = value if isinstance(value,str) else json.dumps(value)
        return {'wait':{'status':{target or self.agent:{'completed':text}},'timed_out':False}}

    def send(self):
        args = host.claim_repair(self.run, self.attempt)
        self.assertEqual(args['target'],self.agent)
        self.assertNotIn('Synthetic unresolved reading problem',args['message'])
        host.repair_sent(self.run,self.attempt,{'arguments':args,'send':{'submission_id':'sent-once'}})

    def reply(self, value=None, target=None):
        return host.finish_repair(self.run,self.attempt,self.wait(
                {'patch':[{'path':'/quote','value':'exact anchor'}]} if value is None else value, target))

    def test_replay_from_original_and_patch(self):
        self.assertEqual(self.first()['paths'], ['/quote'])
        self.send()
        self.assertEqual(self.reply()['status'],'captured')
        result = e.load(self.job['result']['path'])
        self.assertEqual(result,dict(self.review,quote='exact anchor'))
        self.assertEqual(self.job['findings'],self.review['blocking_issues'])
        originals = e.evidence_paths(self.run)
        for name in ('spawn.json','host-return.json','answer.json','initial-diagnostics.json','repair-request.json',
                     'repair-send.json','repair-return.json','native-result.json'):
            self.assertIn(str(self.run / name), originals)
        captured = self.job['captured']
        self.assertEqual(host.verify_capture(captured,self.job,self.run,'reader'),result)
        aggregate = self.run / 'aggregate.json'
        aggregate.write_text(json.dumps({'reader_value_receipt':{'reviews':[self.job['result']]}}))
        @contextmanager
        def session(*args):
            yield {'rounds':[{'round':1,'verdict':'fail'}],'candidates':[{'artifact':{'sha256':'same'}}]}
        with patch.object(lifecycle,'session',session):
            self.assertEqual(e.verify_reviews(self.run,[aggregate])['original_results']['reader'],self.job['result']['sha256'])
            for ref in [captured['answer'],captured['events'],captured['spawn'],*captured['repair'].values()]:
                p = Path(ref['path'])
                saved = p.read_bytes()
                p.write_bytes(saved + b' ')
                with self.assertRaises(ValueError):
                    e.verify_reviews(self.run,[aggregate])
                p.write_bytes(saved)

    def test_negative_goes_directly_to_author(self):
        self.review['quote'] = 'exact anchor'
        self.assertEqual(self.first()['status'],'captured')
        self.assertEqual(host.author(self.run)['1']['reader']['findings'],self.review['blocking_issues'])
        self.assertFalse((self.run / 'repair-request.json').exists())

    def test_wrong_context_and_second_patch_block(self):
        self.first()
        self.send()
        self.assertEqual(self.reply(target='different-reviewer')['status'],'blocked')
        with self.assertRaises(ValueError):
            self.reply()
        self.assertTrue((self.run / 'repair-return.json').is_file())

    def test_disallows_replacement_or_promotion(self):
        self.first()
        self.send()
        self.assertEqual(self.reply(dict(self.review,verdict='PASS'))['status'],'blocked')
        self.assertEqual(host.author(self.run)['1']['reader']['findings'],self.review['blocking_issues'])

    def test_inconsistent_pass_not_captured(self):
        self.review.update(verdict='PASS',status='fail',quote='exact anchor')
        self.assertEqual(self.first()['status'],'blocked')
        self.assertNotIn('result',self.job)

    def test_no_duplicate_send_on_uncertain_resume(self):
        self.first()
        args = host.claim_repair(self.run,self.attempt)
        with self.assertRaises(ValueError):
            host.claim_repair(self.run,self.attempt)
        args['target'] = 'different-agent'
        result = host.repair_sent(self.run,self.attempt,{'arguments':args,'send':{'submission_id':'other'}})
        self.assertEqual(result['status'],'blocked')

    def test_file_receipt_freezes_exact_bytes(self):
        raw = json.dumps(dict(self.review,quote='exact anchor'),indent=2).replace('\n','\r\n').encode()
        supplied = self.run / 'reviewer-return.json'
        supplied.write_bytes(raw)
        receipt = {'review_file':'reviewer-return.json','sha256':hashlib.sha256(raw).hexdigest()}
        self.assertEqual(self.first(receipt)['status'],'captured')
        supplied.write_text('subsequently modified')
        cap = self.job['captured']
        self.assertEqual(Path(cap['file_answer']['path']).read_bytes(),raw)
        self.assertEqual(host.verify_capture(cap,self.job)['verdict'],'FAIL')
        self.assertEqual(e.load(cap['answer']['path']),receipt)

    def test_file_receipt_rejects_redirect_and_symlink(self):
        (self.run / 'reviewer-return.json').symlink_to(self.prompt)
        with self.assertRaises(OSError):
            host.freeze_file(self.run,{'sha256':e.ref(self.prompt)['sha256']})
        self.assertEqual(self.first({'review_file':'../other','sha256':'a'*64})['status'],'blocked')

    def test_invalid_or_out_of_scope_patch_cannot_replace_judgments(self):
        for path in ('/checks','/checks/0/reason','/verdict','/blocking_issues','/blocking_issues/0','/required_fixes/0'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                repair.fields(self.review,[{'path':path,'message':'A faulty broad diagnostic'}])
        for patch_body in (self.review, {'patch':[]}, {'patch':[{'path':'/quote','value':'b'},{'path':'/quote','value':'c'}]},
                           {'patch':[{'path':'/checks/0/reason','value':'Erased judgment'}]}):
            with self.assertRaises(ValueError):
                repair.apply(self.review,{'/quote':['Incorrect anchor']},patch_body)
        with self.assertRaises(ValueError):
            repair.parse('{"verdict":"FAIL","verdict":"PASS"}')

    def test_agent_cannot_bypass_invalid_native_evidence(self):
        self.first()
        self.send()
        self.assertEqual(self.reply({'patch':[{'path':'/quote','value':'still incorrect'}]})['status'],'blocked')
        self.assertFalse((self.run / 'native-result.json').exists())

    def test_precisely_scoped_invalid_enums_and_preserved_free_text(self):
        body = {'reader_value':{'checks':{'presentation':{'action':'preserve','reason':'Keep the native evidence.'},
                'expression':{'direct_expression':{'comparisons':[{'function':'states which limits apply',
                'decision':'revise','reason':'Restore the missing limitation.'}]}}}}}
        action = '/reader_value/checks/presentation/action'
        function = '/reader_value/checks/expression/direct_expression/comparisons/0/function'
        allowed = repair.fields(body,[{'path':action,'message':'Invalid action'},{'path':function,'message':'Invalid function'}])
        def fix(a,f):
            return repair.apply(body,allowed,{'patch':[{'path':action,'value':a},{'path':function,'value':f}]})
        with self.assertRaises(ValueError): fix('revise','scope')
        with self.assertRaises(ValueError): fix('keep','PASS')
        original = copy.deepcopy(body)
        fixed = fix('keep','scope')
        self.assertEqual(body,original)
        self.assertEqual(fixed['reader_value']['checks']['expression']['direct_expression']['comparisons'][0],
                         {'function':'scope','decision':'revise','reason':'Restore the missing limitation.'})
        for p in (action,function):
            with self.assertRaises(ValueError):
                repair.fields(fixed,[{'path':p,'message':'Must not overwrite a valid enum'}])

    def test_array_repairs_preserve_original_content_and_order(self):
        body = {'findings':'Retain this objection.', 'checks':[{'result':'FAIL'}]}
        allowed = repair.fields(body,[{'path':p,'message':'Wrong shape or missing item'} for p in
                                      ['/findings','/checks/1','/checks/2']])
        values = [{'path':'/findings','value':['Retain this objection.']},
                  {'path':'/checks/1','value':{}},{'path':'/checks/2','value':{}}]
        self.assertEqual(repair.apply(body,allowed,{'patch':values})['checks'][0],{'result':'FAIL'})
        values[0]['value']=['Different assessment']
        with self.assertRaises(ValueError): repair.apply(body,allowed,{'patch':values})

if __name__ == '__main__':
    unittest.main()
