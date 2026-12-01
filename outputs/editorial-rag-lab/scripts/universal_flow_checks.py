"""Meaningful boundary tests for public/private separation and fact rendering."""
import copy, json, unittest
from universal_flow import fixtures, compile_prompt, render_answer, inspect_answer, public_contract, ROOT, save

class PublicationBoundaries(unittest.TestCase):
    def setUp(self):
        self.c=fixtures()[0]
        self.a={'id':'U01','title':'Место для общих и отдельных занятий',
          'body':'Вы возвращаетесь домой и собираетесь вместе на кухне. Затем каждый занимается своим делом. Ребенок играет у себя, взрослые отдыхают в своей комнате. Еще одну комнату можно оставить для того, что важно вам. Посмотрим на возможный сценарий жизни.',
          'cta':'Посмотреть сценарий жизни',
          'captions':[{'object_id':o['id'],'text':'Место для привычных занятий'} for o in self.c['visual_objects']],
          'manager_cue':'Уточните назначение свободной комнаты.'}
    def errors(self,a=None):
        a=a or self.a;r,_=render_answer(a,self.c,strict=False)
        return inspect_answer(a,r,self.c)['errors']
    def test_unknown_top_level_never_sent(self):
        self.c['internal']['sensitive_nested']={'secret':'SENTINEL-PRIVACY-X'}
        self.c['crm_raw']='SENTINEL-CRM-X'
        for arm in ['legacy_adapter','publication_contract']:
            p=compile_prompt(arm,[self.c])
            self.assertNotIn('SENTINEL',p);self.assertNotIn('987654',p)
    def test_exact_value_and_provenance(self):
        self.a['body']='Для вашей семьи: {{F1}}.'
        r,l=render_answer(self.a,self.c)
        self.assertEqual(r['body'],'Для вашей семьи: 3 комнаты и отдельная кухня.')
        self.assertEqual(l,[{'field':'body','fact_id':'F1',**{k:self.c['facts']['F1'][k] for k in ['source','exact']}}])
    def test_unknown_fact_blocks_strict_render(self):
        self.a['body']='{{F3}}'
        with self.assertRaises(ValueError):render_answer(self.a,self.c)
        self.assertIn('unknown_fact_token',self.errors())
    def test_duplicate_object_rejected(self):
        self.a['captions'].append(copy.deepcopy(self.a['captions'][0]))
        self.assertIn('object_binding',self.errors())
    def test_missing_object_rejected(self):
        self.a['captions'].pop();self.assertIn('object_binding',self.errors())
    def test_unknown_object_rejected(self):
        self.a['captions'][0]['object_id']='sky';self.assertIn('object_binding',self.errors())
    def test_unlocked_numeric_claim_rejected(self):
        self.a['body']+=' До метро 5 минут.'
        self.assertIn('unlocked_number',self.errors())
    def test_broken_token_rejected(self):
        self.a['body']+=' {{F}}';self.assertIn('malformed_token',self.errors())
    def test_literal_private_value_rejected(self):
        self.a['body']+=' Ваш бюджет 987654 руб..';self.assertIn('private_literal',self.errors())
    def test_public_has_no_working_cue(self):
        from universal_runner import client_package
        r,_=render_answer(self.a,self.c)
        self.assertNotIn('manager_cue',client_package(r))
    def test_semantic_gap_is_not_hidden(self):
        self.a['body']+=' В квартире есть четвертая жилая комната.'
        # Deliberate counterexample: the lightweight code guard is NOT a semantic fact checker.
        self.assertNotIn('unlocked_number',self.errors())
        r,_=render_answer(self.a,self.c)
        self.assertIn('not proven',inspect_answer(self.a,r,self.c)['semantic_status'])

if __name__=='__main__':
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(PublicationBoundaries))
    save(ROOT/'qa/boundary-tests.json',{'tests':result.testsRun,'passed':result.wasSuccessful(),
      'failures':len(result.failures),'errors':len(result.errors),'claim':'Boundary behavior only; not prose quality or semantic accuracy'})
    raise SystemExit(0 if result.wasSuccessful() else 1)
