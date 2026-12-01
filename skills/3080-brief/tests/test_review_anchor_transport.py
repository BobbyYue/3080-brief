"""Reviewers choose the disposition; registered IDs supply only the original locations."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import defensive_expression
import direct_expression
import review_wire


class RegisteredAnchorTest(unittest.TestCase):
    text = 'A faster draft does not mean less review.\nA faster draft does not mean less review.'

    def test_distinct_repeated_locations_do_not_share_judgment(self):
        form = defensive_expression.template(self.text)
        self.assertEqual(len(form['items']), 2)
        first, second = form['items']
        reply = {'items': [{'issue_id': second['issue_id'], 'classification': 'excess'}]}
        expanded = review_wire.expand(reply, form)['items']
        self.assertEqual(len(expanded), 1)
        row = expanded[0]
        self.assertEqual(row['start'], second['start'])
        self.assertNotEqual(row['start'], first['start'])
        self.assertEqual(row['quote'], self.text[row['start']:row['end']])
        self.assertEqual(row['classification'], 'excess')
        self.assertNotIn('reason', row)
        self.assertNotIn('attribution', row)
        self.assertNotIn('excess_spans', row)

    def test_stale_ids_and_explicit_conflicts_keep_failing(self):
        form = defensive_expression.template(self.text)
        reply = {'items':[{'issue_id':'unregistered'},{'issue_id':form['items'][0]['issue_id'], 'start':999}]}
        rows = review_wire.expand(reply, form)['items']
        self.assertNotIn('quote', rows[0])
        self.assertEqual(rows[1]['start'], 999)
        self.assertTrue(defensive_expression.validate({'items':rows}, self.text))

    def test_direct_statement_metadata_never_supplies_a_decision(self):
        form = direct_expression.template('不能按这个倍数估算人数。', 'after')
        ref = form['comparisons'][0]
        reply = {'comparisons':[{'id':ref['id']}]}
        result = review_wire.expand(reply, form)['comparisons'][0]
        self.assertEqual(result['occurrences'], ref['occurrences'])
        self.assertEqual(result['quote'], ref['quote'])
        self.assertNotIn('reason', result)
        self.assertNotIn('decision', result)
        self.assertNotIn('function', result)
        self.assertEqual(reply['comparisons'], [{'id':ref['id']}])
