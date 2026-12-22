#!/usr/bin/env python3
"""Offline migration to ConfigVersion 7. Run as amp, with AMP instance stopped."""
import argparse, datetime, json, os, pathlib, re, shutil, subprocess, tempfile, importlib.util
ROOT=pathlib.Path('/home/amp/.ampdata/instances')
UUID='28f7e025-15bf-4ccd-87c8-4f73c90659e2'
FILES=['GenericModule.kvp','configmanifest.json','metaconfig.json','hogwarts-roleplay/server/hrp-launch.py']
def kvp(p):
    return dict(l.split('=',1) for l in p.read_text().splitlines() if '=' in l and not l.startswith('#'))
def load(p): return json.loads(p.read_text())
def compact(v): return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def require(ok,msg):
    if not ok: raise ValueError(msg)
def atomic(p,data,mode):
    fd,tmp=tempfile.mkstemp(dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.chmod(tmp,mode); os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def stopped(name):
    r=subprocess.run(['ampinstmgr','--ShowInstancesTable'],cwd='/tmp',capture_output=True,text=True,check=True)
    # Use full instance list instead of truncated table for identity; table prefix must be unique.
    rows=[l.split('│') for l in r.stdout.splitlines() if '│' in l]
    matches=[r for r in rows if r[0].strip()==name or (r[0].strip().endswith('...') and name.startswith(r[0].strip()[:-3]))]
    require(len(matches)==1 and len(matches[0])>=6,'Cannot establish instance state')
    require(not matches[0][-1].strip(),'Stop AMP instance first')
def plan(base,repo):
    cur=kvp(base/FILES[0]); tpl=kvp(repo/'hogwarts-roleplay.kvp')
    require(cur.get('Meta.AppConfigId')==tpl.get('Meta.AppConfigId')==UUID,'Wrong template identity')
    require(cur.get('Meta.ConfigVersion') in ('2','3','7') and tpl.get('Meta.ConfigVersion')=='8','Only versions 2/3/7 -> 8 supported')
    require(cur.get('Meta.OriginalSource')==repo.name,'Source mismatch')
    fields=load(repo/'hogwarts-roleplayconfig.json'); meta=load(repo/'hogwarts-roleplaymetaconfig.json')
    require(len(fields)==55 and meta==[],'Unexpected target manifest')
    settings=json.loads(cur['App.AppSettings']); require(isinstance(settings,dict),'Unexpected AppSettings')
    require(all(isinstance(v,str) for v in settings.values()),'AppSettings values are not strings; inspect schema before migration')
    ports=json.loads(cur['App.Ports']); require(len(ports)==1 and ports[0]['Ref']=='ServerPort' and ports[0]['Protocol']==2,'Unexpected port definition')
    port=ports[0]['Port']; require(str(port)==settings['$ServerPort'],'Port mismatch; resolve before migration')
    server=base/'hogwarts-roleplay/server'; require((server/'ArcaneMPServer').is_file(),'Server binary missing')
    spec=importlib.util.spec_from_file_location('hrp_launcher',repo/'hrp-launch.py'); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    envmap=json.loads(tpl['App.EnvironmentVariables']); defaults={f['FieldName']:f['DefaultValue'] for f in fields}; new={k:str(v) for k,v in defaults.items()}
    require(len(new)==55,'Duplicate fields')
    for k in new:
        if k in settings: new[k]=settings[k]
    configs={'server':mod.read(server/'server.json'),'db':mod.read(server/'data/hmp-mysql.json')}
    for e,target,key,kind,bounds,default in mod.SPEC:
        field=envmap[e][2:-2]; require(field in new,'Unknown launcher field')
        val=mod.get(configs[target],key,None)
        if val is not None and field not in ('$MaxUsers','$ApplicationIPBinding','$ServerPort'):
            val=mod.convert(val,kind,bounds,key); new[field]=str(val).lower() if isinstance(val,bool) else str(val)
    # Do not activate resource changes on migration.
    for k in ('hrp_enable_resources','hrp_disable_resources','hrp_cf_ids'): new[k]=''
    new['hrp_cf_mode']='preserve'
    require(new['hrp_db_password']!='','Database password missing; configure dedicated DB before migration')
    require(new['hrp_password']!=new['hrp_db_password'],'Game and DB passwords match; rotate credentials first')
    env={e:new[v[2:-2]] for e,v in envmap.items()}
    paths,configs=mod.prepare(server,env,probe=False); mod.extended(server,env,paths,configs); mod.content_plan(server,env,configs)
    # Keep installed port metadata and numeric protocol representation.
    changes={k:tpl[k] for k in ('App.ExitTimeout','App.ExecutableLinux','App.HasReadableConsole','App.RapidStartup','App.EnvironmentVariables')}
    changes['App.UpdateSources']=compact(load(repo/'hogwarts-roleplayupdates.json'))
    changes['App.AppSettings']=compact(new); changes['Meta.ConfigVersion']='8'
    # Preserve all unrelated lines and settings; version line last.
    lines=(base/FILES[0]).read_text().splitlines(); out=[]
    for l in lines:
        k=l.split('=',1)[0]
        if k not in changes: out.append(l)
    out.extend(k+'='+v for k,v in changes.items())
    return {FILES[0]: ('\n'.join(out)+'\n').encode(),FILES[1]:(repo/'hogwarts-roleplayconfig.json').read_bytes(),FILES[2]:(repo/'hogwarts-roleplaymetaconfig.json').read_bytes(),FILES[3]:(repo/'hrp-launch.py').read_bytes()},port

def main():
    p=argparse.ArgumentParser(); p.add_argument('instance',choices=['HogwartsRoleplay01','HogwartsUpgradeTest01']); g=p.add_mutually_exclusive_group(required=True); g.add_argument('--dry-run',action='store_true'); g.add_argument('--apply',action='store_true'); g.add_argument('--rollback',type=pathlib.Path); a=p.parse_args()
    os.umask(0o077); base=ROOT/a.instance; repo=ROOT/'ADS01/Plugins/ADSModule/DeploymentTemplates/LOCAL-HogwartsRP-main'; stopped(a.instance)
    if a.rollback:
        backup=a.rollback.resolve(); require(backup.parent==base/'Backups' and backup.name.startswith('hrp-migration-'),'Invalid backup path'); manifest=load(backup/'files.json'); require(set(manifest)==set(FILES),'Invalid backup manifest')
        for f in reversed(FILES):
            mode=manifest[f]; dest=base/f
            if mode is None: dest.unlink(missing_ok=True)
            else: atomic(dest,(backup/f).read_bytes(),mode)
        print('Rollback completed; game configuration not rolled back.'); return
    data,port=plan(base,repo); print('Migration 2/3/7 -> 8; port preserved:',port); print('Files:',', '.join(data)); print('Game JSON, database and resources are not written.')
    if a.dry_run: print('Dry-run passed; no files changed.'); return
    backup=base/'Backups'/('hrp-migration-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')); backup.mkdir(parents=True,mode=0o700)
    manifest={}
    for f in FILES:
        dest=base/f; require(not dest.is_symlink(),'Unexpected symlink'); manifest[f]=dest.stat().st_mode & 0o777 if dest.exists() else None
        if dest.exists():
            target=backup/f; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(dest,target); target.chmod(0o600)
    (backup/'files.json').write_text(compact(manifest)); done=[]
    try:
        for f in reversed(FILES):
            atomic(base/f,data[f],0o700 if f==FILES[3] else 0o600); done.append(f)
    except Exception:
        for f in reversed(done):
            if manifest[f] is None: (base/f).unlink()
            else: atomic(base/f,(backup/f).read_bytes(),manifest[f])
        raise
    print('Migration written. Backup:',backup); print('Validate AMP UI before starting game.')
if __name__=='__main__':
    try: main()
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError) as e:
        # Avoid echoing raw configuration values.
        print('Migration blocked:',str(e) if type(e) is ValueError else type(e).__name__); raise SystemExit(1)
