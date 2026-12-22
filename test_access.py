import importlib.util,pathlib,tempfile,unittest,json,os
R=pathlib.Path(__file__).parent
def load(name):
 s=importlib.util.spec_from_file_location(name,R/(name+'.py')); m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
L=load('hrp-launch'); D=load('alrp-discord')
class Access(unittest.TestCase):
 def test_config(self):
  with tempfile.TemporaryDirectory() as t:
   b=pathlib.Path(t); e={x:str(v) for x,_,_,_,_,v in L.SPEC};e['HRP_DB_PASSWORD']='fixture';p,c=L.prepare(b,e,False);L.extended(b,e,p,c);self.assertFalse(c['foundation-core']['tickets']['required']);e['HRP_ACCESS_MODE']='discord';self.assertRaises(ValueError,L.extended,b,e,p,c);e.update(HRP_ACCESS_MODE='manual',HRP_JOIN_ADDRESS='example.org:27016',HRP_ACCESS_ALLOW='abc');L.extended(b,e,p,c);self.assertTrue(c['foundation-core']['tickets']['required']);L.install_access(b);self.assertTrue((b/'resources/alrp-access/server.js').exists())
 def test_ticket(self):
  with tempfile.TemporaryDirectory() as t:
   b=pathlib.Path(t);(b/'data').mkdir();c=dict(mode='manual',allow='abc',deny='',address='example.org:27016');link=D.issue(b,c,'abc','manual');self.assertIn('?ticket=',link);self.assertRaises(ValueError,D.issue,b,c,'other','manual');c['deny']='abc';self.assertRaises(ValueError,D.issue,b,c,'abc','manual')
