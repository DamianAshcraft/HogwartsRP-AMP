from test_launcher import m
import tempfile,pathlib,unittest,zipfile,json
class Content(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.b=pathlib.Path(t.name)
 def archive(self,entries):
  p=self.b/'test.zip'
  with zipfile.ZipFile(p,'w') as z:
   for k,v in entries.items(): z.writestr(k,v)
  return p
 def test_import_toggle(self):
  p=self.archive({'release/resources/hrp-school/package.json':'{"name":"hrp-school"}','release/resources/hrp-school/dist/main.js':'// fixture','release/resources/hrp-school/paks/test.pak':'fixture'})
  self.assertEqual(m.import_archive(self.b,p),['hrp-school']); m.move_resource(self.b,'hrp-school',True); self.assertTrue((self.b/'resources/hrp-school/paks/test.pak').exists()); m.move_resource(self.b,'hrp-school',False); self.assertRaises(ValueError,m.import_archive,self.b,p)
 def test_traversal(self):
  self.assertRaises(ValueError,m.import_archive,self.b,self.archive({'../bad':'x'}))
 def test_mods(self):
  c={'server':{'mod':{'curseforge':{'mods':['123']}}},'state':{}}
  m.content_plan(self.b,{},c); self.assertEqual(c['server']['mod']['curseforge']['mods'],['123']); m.content_plan(self.b,{'HRP_CURSEFORGE_MODE':'replace','HRP_CURSEFORGE_IDS':'456, 789 456'},c); self.assertEqual(c['server']['mod']['curseforge']['mods'],['456','789']); self.assertRaises(ValueError,m.mod_ids,'abc')
 def test_protect(self):
  self.assertRaises(ValueError,m.move_resource,self.b,'hmp-core',False); self.assertRaises(ValueError,m.content_plan,self.b,{'HRP_ENABLE_RESOURCES':'x','HRP_DISABLE_RESOURCES':'x'},{'server':{},'state':{}})
if __name__=='__main__': unittest.main()
