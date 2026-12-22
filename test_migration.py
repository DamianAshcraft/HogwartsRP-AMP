import importlib.util, pathlib, tempfile, json, unittest
R=pathlib.Path(__file__).parent
s=importlib.util.spec_from_file_location('migration',R/'hrp-migrate.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
class Migration(unittest.TestCase):
 def test_versions(self):
  for version,port in [('2',27015),('3',27016),('7',27016)]:
   with tempfile.TemporaryDirectory() as t:
    b=pathlib.Path(t); srv=b/'hogwarts-roleplay/server'; (srv/'data').mkdir(parents=True); (srv/'ArcaneMPServer').touch()
    (srv/'server.json').write_text(json.dumps({'password':'game-secret','port':port})); (srv/'data/hmp-mysql.json').write_text(json.dumps({'password':'db-secret','database':'isolated','user':'isolated'}))
    settings={'$ServerPort':str(port),'$MaxUsers':'128','$ApplicationIPBinding':'0.0.0.0'}
    (b/'GenericModule.kvp').write_text('\n'.join([f'Meta.AppConfigId={m.UUID}',f'Meta.ConfigVersion={version}',f'Meta.OriginalSource={R.name}', 'App.AppSettings='+json.dumps(settings),'App.Ports='+json.dumps([{'Ref':'ServerPort','Protocol':2,'Port':port}]),'App.Custom=keep']))
    data,p=m.plan(b,R); self.assertEqual(p,port); text=data[m.FILES[0]].decode(); self.assertIn('App.Custom=keep',text); self.assertIn('Meta.ConfigVersion=8',text); self.assertIn('game-secret',text); self.assertIn('db-secret',text); self.assertEqual(len(json.loads(data[m.FILES[1]])),55)
    self.assertFalse((srv/'hrp-launch.py').exists())
if __name__=='__main__': unittest.main()
