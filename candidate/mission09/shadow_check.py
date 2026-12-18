"""Locally run pinned Mission 08 domain fixtures against original and new comparator."""
import pathlib,runpy,json,sys,collections
import os,hashlib
R=pathlib.Path(__file__).parent
from mission09 import compare
anchor=pathlib.Path(os.environ['AZWORX_ANCHORS'])
pin_data=json.loads((R/'shadow-pins.json').read_text())
runner=anchor/'artificial-intelligence/tests/run_cases.py'
assert hashlib.sha256(runner.read_bytes()).hexdigest()=='005dab313b443fd004c6cc8cf09584934b902f8ec41142812656bd04b9dd577d'
old=runpy.run_path(str(runner))
counts={}
for pin in pin_data:
 p=anchor/pin['repo'];count=collections.Counter()
 for file,expected in pin['hashes'].items():
  assert hashlib.sha256((p/file).read_bytes()).hexdigest()==expected,file
 for name in sorted(k for k in pin['hashes'] if k.endswith('/test_cases.json')):
  d=(p/name).parent;f=old['load_examples'](d/'examples.py')
  for c in old['read_json'](d/'test_cases.json')['cases']:
   try:actual=f[c['function']](**c['input'])
   except Exception as e:
    former=type(e).__name__==c.get('expected_exception')
    candidate=type(e).__name__==c.get('expected_exception')
   else:
    a=c.get('abs_tol',0);r=c.get('rel_tol',0)
    former=not c.get('expected_exception') and old['equal'](actual,c['expected'],a,r)
    candidate=not c.get('expected_exception') and compare(actual,c['expected'],abs_tol=a,rel_tol=r,numeric='legacy_m08')['matched']
   if not former or not candidate: print('FAIL',pin['repo'],d.name,c['id'],former,candidate)
   count['total']+=1;count['old_pass']+=bool(former);count['candidate_pass']+=bool(candidate);count['parity']+=former==candidate
 counts[pin['repo']]=dict(count)
print(json.dumps(counts,indent=2))
assert sum(x['total'] for x in counts.values())==586
assert all(x['total']==x['old_pass']==x['candidate_pass']==x['parity'] for x in counts.values())
