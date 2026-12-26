import unittest, json, math, tempfile
from pathlib import Path
from engine import run
from app import render, export

class DemoTests(unittest.TestCase):
    def test_scenarios_and_rows(self):
        outputs=[]
        for scenario in (1,2,3):
            data=run(scenario);outputs.append(data)
            self.assertEqual(len(data['metrics']),4)
            self.assertTrue(data['rows']);self.assertTrue(data['points'])
            self.assertTrue(all(len(r)==len(data['columns']) for r in data['rows']))
            self.assertTrue(all(math.isfinite(v) for _,a,b in data['points'] for v in (a,b)))
            self.assertEqual(data,run(scenario))
            json.dumps(data,allow_nan=False)
        self.assertNotEqual(outputs[0],outputs[2])
    def test_render_and_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            export(tmp,2)
            root=Path(tmp)
            self.assertIn('scope & assumptions',(root/'index.html').read_text(encoding='utf-8').lower().replace('&amp;','&'))
            self.assertIn('<table>',(root/'details.html').read_text(encoding='utf-8'))
            self.assertIn('Run analysis',render(2))
            self.assertTrue(json.loads((root/'results.json').read_text(encoding='utf-8'))['rows'])
    def test_project_invariant(self):
        data=run(2)
        self.assertTrue(all(0<=row[1]<=28 and 0<=row[2]<=28 for row in data['rows']))

if __name__=='__main__':unittest.main()
