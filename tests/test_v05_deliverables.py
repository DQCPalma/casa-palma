import json,unittest
from pathlib import Path
from PIL import Image
R=Path(__file__).resolve().parents[1];O=R/'model/interiors-v05'
class V05Tests(unittest.TestCase):
 def test_cad_preserved(self):
  d=json.loads((O/'geometry-audit.json').read_text());self.assertEqual(len(d['source_meshes_preserved']),34);self.assertTrue(all(x['max_vertex_error_m']<1e-6 for x in d['source_meshes_preserved']))
 def test_glazing(self):
  d=json.loads((O/'geometry-audit.json').read_text());self.assertFalse(d['horizontal_passage_blockers']);self.assertAlmostEqual(d['measured_clear_height_m'],1.91,places=5);self.assertFalse(d['all_access_validated']);b=json.loads((O/'build-report.json').read_text());self.assertAlmostEqual(b['glazing']['cad_local_y'],-2.7285368927,places=8)
 def test_pool_fit(self):
  d=json.loads((O/'pool-compatibility.json').read_text());self.assertTrue(d['pool_inside_envelope']);self.assertAlmostEqual(d['cad_envelope_area_m2'],27.412315,places=6);self.assertTrue(all(x['within_envelope_tolerance_1mm'] for x in d['assemblies']));self.assertTrue(.70<=d['pool_water_depth_actual_m']<=.75);self.assertFalse(d['all_exterior_validated'])
 def test_pilots_and_matrix(self):
  for n in ['living','kitchen','terrace']:
   with Image.open(O/('v05-'+n+'.png')) as im:self.assertEqual(im.size,(1600,900));self.assertTrue(any(a!=b for a,b in im.getextrema()[:3]))
  rows=json.loads((O/'finish-matrix.json').read_text());self.assertEqual(len(rows),82);self.assertTrue(all(x['source'] and x['status'] for x in rows));self.assertTrue((O/'Casa_Palma_Materials_v05.blend').stat().st_size>1000)
if __name__=='__main__':unittest.main()
