from pathlib import Path
import json,hashlib,unittest,re,urllib.parse
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/visual-v06'
class V06Checks(unittest.TestCase):
 def test_space_coverage(self):
  vs=json.loads((O/'views.json').read_text(encoding='utf-8'));self.assertEqual(len(vs),24);rooms={v['room'] for v in vs};self.assertEqual(len(rooms),12)
  for room in rooms:self.assertGreaterEqual(sum(v['room']==room for v in vs),2)
 def test_render_files(self):
  records=json.loads((O/'render-log.json').read_text(encoding='utf-8'));self.assertEqual(len(records),30)
  for r in records:
   p=R/r['file'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),r['sha256'])
   with Image.open(p) as im:self.assertEqual(list(im.size),r['resolution'])
  self.assertEqual(sum(r['resolution']==[3840,2160] for r in records),6)
 def test_originals(self):
  rows=json.loads((O/'originals-manifest.json').read_text())['files'];self.assertEqual(len(rows),6)
  for r in rows:self.assertEqual(hashlib.sha256((R/r['path']).read_bytes()).hexdigest(),r['sha256'])
 def test_source_preservation(self):
  for manifest in ['interiors-v05','architecture-v04','hybrid-v03','production','production-v02','recovery']:
   d=json.loads((R/('data/audit/'+manifest+'-manifest.json')).read_text())
   for r in d['files']:self.assertEqual(hashlib.sha256((R/r['path']).read_bytes()).hexdigest(),r['sha256'],r['path'])
 def test_gallery_links_and_status(self):
  h=(O/'index.html').read_text(encoding='utf-8');self.assertIn('Estudo 4K',h);self.assertNotIn('https://',h)
  for link in re.findall(r'(?:src|href)="([^"$]+)"',h):
   if '${' in link:continue
   path=urllib.parse.unquote(link.split('#')[0]);self.assertTrue((O/path).resolve().exists(),link)
 def test_geometry(self):
  d=json.loads((O/'preflight.json').read_text());self.assertEqual(len(d['cad_and_roof_checks']),34);self.assertTrue(d['v05_preserved']);self.assertFalse(d['architectural_approval'])
unittest.main()
