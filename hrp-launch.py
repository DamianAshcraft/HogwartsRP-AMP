#!/usr/bin/env python3
import os, json, pathlib, tempfile, socket, math, sys, shutil, datetime
BASE=pathlib.Path(__file__).resolve().parent
SPEC=[['HRP_MAXPLAYERS', 'server', 'maxplayers', 'number', (1, 128), 128], ['HRP_HOST', 'server', 'host', 'text', None, '0.0.0.0'], ['HRP_PORT', 'server', 'port', 'number', (1024, 65535), 27015], ['HRP_PASSWORD', 'server', 'password', 'password', None, ''], ['HRP_PACKAGE_SECRET', 'server', 'package-secret', 'password', None, ''], ['HRP_SERVER_TOKEN', 'server', 'server-token', 'password', None, ''], ['HRP_MAP', 'server', 'map', 'text', None, ''], ['HRP_DOWNLOAD_URL', 'server', 'download-url', 'text', None, ''], ['HRP_BACKGROUND_THREADS', 'server', 'background-threads', 'number', (-1, 256), -1], ['HRP_REPLICATION_THREADS', 'server', 'replication-threads', 'number', (-1, 256), -1], ['HRP_PENDING_CONNECTIONS', 'server', 'pending-connections', 'number', (1, 4096), 32], ['HRP_PENDING_CONNECTIONS_PER_ADDRESS', 'server', 'pending-connections-per-address', 'number', (1, 4096), 4], ['HRP_MAX_DOWNLOADING', 'server', 'max-downloading', 'number', (0, 4096), 0], ['HRP_SLOW_PACKET_HANDLER_MS', 'server', 'slow-packet-handler-ms', 'number', (1, 60000), 10], ['HRP_SLOW_SCRIPT_MS', 'server', 'slow-script-ms', 'number', (1, 60000), 50], ['HRP_MOD_AUTORESPAWN', 'server', 'mod.autoRespawn', 'checkbox', None, 'true'], ['HRP_MOD_GEARTRAITS', 'server', 'mod.gearTraits', 'checkbox', None, 'true'], ['HRP_MOD_BROOMSPEEDMULTIPLIER', 'server', 'mod.broomSpeedMultiplier', 'text', None, '1.0'], ['HRP_MOD_GEARSTATMULTIPLIER', 'server', 'mod.gearStatMultiplier', 'text', None, '1.0'], ['HRP_MOD_BROOMUPGRADETIER', 'server', 'mod.broomUpgradeTier', 'number', (0, 3), '0'], ['HRP_DB_HOST', 'db', 'host', 'text', None, '127.0.0.1'], ['HRP_DB_PORT', 'db', 'port', 'number', (1, 65535), 3306], ['HRP_DB_DATABASE', 'db', 'database', 'text', None, ''], ['HRP_DB_USER', 'db', 'user', 'text', None, ''], ['HRP_DB_PASSWORD', 'db', 'password', 'password', None, ''], ['HRP_DB_CONNECTIONLIMIT', 'db', 'connectionLimit', 'number', (1, 256), 10], ['HRP_DB_CONNECTTIMEOUT', 'db', 'connectTimeout', 'number', (100, 120000), 10000], ['HRP_DB_QUEUELIMIT', 'db', 'queueLimit', 'number', (0, 100000), 0]]
def fail(msg): raise ValueError(msg)
def read(path):
    if path.exists():
        data=json.loads(path.read_text())
        if not isinstance(data,dict): fail('Expected JSON object: '+path.name)
        return data
    return {}
def put(obj,key,value):
    parts=key.split('.')
    for part in parts[:-1]: obj=obj.setdefault(part,{})
    obj[parts[-1]]=value
def get(obj,key,default):
    for part in key.split('.'):
        if not isinstance(obj,dict) or part not in obj: return default
        obj=obj[part]
    return obj
def convert(value,kind,bounds,key):
    if kind=='number':
        if isinstance(value,bool): fail('Invalid integer: '+key)
        try: value=int(str(value))
        except ValueError: fail('Invalid integer: '+key)
        if not bounds[0]<=value<=bounds[1]: fail('Out of range: '+key)
    elif kind=='checkbox':
        if str(value).lower() not in ('true','false'): fail('Invalid boolean: '+key)
        value=str(value).lower()=='true'
    elif key.endswith('Multiplier'):
        try: value=float(value)
        except (ValueError,TypeError): fail('Invalid decimal: '+key)
        if not math.isfinite(value) or not 0.1<=value<=10: fail('Multiplier out of range: '+key)
    elif not isinstance(value,str): fail('Invalid text: '+key)
    return value
def prepare(base,env,probe=True):
    paths={'server':base/'server.json','db':base/'data/hmp-mysql.json'}
    configs={k:read(v) for k,v in paths.items()}
    apply=env.get('HRP_APPLY','false').lower()
    if apply not in ('true','false'): fail('AMP Apply Settings variable unresolved')
    for e,target,key,kind,bounds,default in SPEC:
        current=get(configs[target],key,default)
        if apply=='true' or (target=='server' and key in ('host','port','maxplayers')):
            if e not in env or env[e].startswith('{{'): fail('Missing AMP setting: '+e)
            current=env[e]
        put(configs[target],key,convert(current,kind,bounds,key))
    s,d=configs['server'],configs['db']; d.setdefault('enabled',True)
    if d['enabled'] is not True: fail('Foundations database must be enabled')
    if not all(d.get(k) for k in ('host','database','user','password')): fail('Database settings incomplete')
    if not s['password'] or s['password']==d['password']: fail('Set a unique game password; rotate exposed database credentials')
    if not (s.get('package-secret') or s.get('server-token')): fail('Set package secret or server token')
    if s['port']==d['port']: fail('Game and database ports must differ')
    if probe:
        try:
            with socket.create_connection((d['host'],d['port']),timeout=5): pass
        except OSError: fail('Database TCP endpoint unreachable')
        for typ in (socket.SOCK_STREAM,socket.SOCK_DGRAM):
            try:
                with socket.socket(socket.AF_INET,typ) as sock: sock.bind((s['host'],s['port']))
            except OSError: fail('Game bind address or port unavailable')
    return paths,configs
def write(paths,configs):
    changed=[k for k in paths if not paths[k].exists() or read(paths[k])!=configs[k]]
    if not changed: return
    backup=paths['server'].parent/'.hrp-config-backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True,mode=0o700)
    staged={}
    try:
        for k in changed:
            path=paths[k]; path.parent.mkdir(parents=True,exist_ok=True)
            if path.exists(): shutil.copyfile(path,backup/(k+'.json')); (backup/(k+'.json')).chmod(0o600)
            fd,tmp=tempfile.mkstemp(dir=path.parent); staged[k]=pathlib.Path(tmp)
            with os.fdopen(fd,'w') as f: json.dump(configs[k],f,indent=2); f.write('\n')
        done=[]
        try:
            for k,tmp in staged.items(): os.replace(tmp,paths[k]); done.append(k)
        except OSError:
            for k in done:
                old=backup/(k+'.json')
                if old.exists(): os.replace(old,paths[k])
                else: paths[k].unlink()
            raise
    finally:
        for tmp in staged.values(): tmp.unlink(missing_ok=True)
def main():
    os.umask(0o077)
    try:
        binary=BASE/'ArcaneMPServer'
        if not os.access(binary,os.X_OK): fail('Run AMP application update first')
        paths,configs=prepare(BASE,os.environ); write(paths,configs)
        env={k:v for k,v in os.environ.items() if not k.startswith('HRP_')}
        env['LD_LIBRARY_PATH']=str(BASE)+(':'+env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
        os.chdir(BASE); print('[HRP] Configuration validated; starting ArcaneMP',flush=True)
        os.execve(binary,[str(binary)],env)
    except (ValueError,OSError,TypeError) as e:
        print('[HRP] Startup blocked: '+(str(e) if isinstance(e,ValueError) and not isinstance(e,json.JSONDecodeError) else 'Configuration or filesystem error'),file=sys.stderr); sys.exit(1)
if __name__=='__main__': main()
