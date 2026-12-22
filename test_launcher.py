import importlib.util, tempfile, pathlib, json, unittest
spec=importlib.util.spec_from_file_location('launcher',pathlib.Path(__file__).with_name('hrp-launch.py')); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.b=pathlib.Path(self.tmp.name); self.e={x:str(v) for x,_,_,_,_,v in m.SPEC}; self.e['HRP_DB_PASSWORD']='db-fixture'
 def prepare(self): return m.prepare(self.b,self.e,False)
 def test_first_start_and_persistence(self):
  p,c=self.prepare(); self.assertTrue(c['server']['password']); self.assertTrue(c['server']['package-secret']); self.assertEqual(c['db']['database'],'hogwartsrp'); m.write(p,c); _,d=self.prepare(); self.assertEqual(c,d); self.assertEqual(p['server'].stat().st_mode & 0o777,0o600); self.assertNotIn('db-fixture',p['state'].read_text())
 def test_migration_and_panel_changes(self):
  (self.b/'server.json').write_text(json.dumps({'port':3306,'password':'old-game','package-secret':'old-secret','mod':{'curseforge':{'mods':[1]},'gearTraits':False}})); (self.b/'data').mkdir(); (self.b/'data/hmp-mysql.json').write_text(json.dumps({'database':'custom','user':'custom','password':'old-db','custom':42})); p,c=self.prepare(); self.assertEqual(c['server']['port'],27015); self.assertEqual(c['db']['database'],'custom'); self.assertEqual(c['server']['mod']['curseforge']['mods'],[1]); self.assertFalse(c['server']['mod']['gearTraits']); m.write(p,c); self.e['HRP_MOD_GEARTRAITS']='false'; p,c=self.prepare(); m.write(p,c); self.e['HRP_MOD_GEARTRAITS']='true'; _,c=self.prepare(); self.assertTrue(c['server']['mod']['gearTraits']); self.assertEqual(c['db']['custom'],42)
 def test_missing_database(self):
  self.e['HRP_DB_PASSWORD']=''; self.assertRaisesRegex(ValueError,'Database credentials missing',self.prepare); self.assertFalse((self.b/'server.json').exists())
 def test_invalid_values(self):
  self.e['HRP_PASSWORD']='db-fixture'; self.assertRaisesRegex(ValueError,'passwords match',self.prepare); self.e['HRP_PASSWORD']=''; self.e['HRP_PORT']='3306'; self.assertRaises(ValueError,self.prepare); self.e['HRP_PORT']='70000'; self.assertRaises(ValueError,self.prepare)
if __name__=='__main__': unittest.main()
