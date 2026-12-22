#!/usr/bin/env python3
import os, json, pathlib, tempfile, socket, math, sys, shutil, datetime, secrets, hashlib
BASE=pathlib.Path(__file__).resolve().parent
SPEC=[['HRP_MAXPLAYERS', 'server', 'maxplayers', 'number', (1, 128), 128], ['HRP_HOST', 'server', 'host', 'text', None, '0.0.0.0'], ['HRP_PORT', 'server', 'port', 'number', (1024, 65535), 27015], ['HRP_PASSWORD', 'server', 'password', 'password', None, ''], ['HRP_PACKAGE_SECRET', 'server', 'package-secret', 'password', None, ''], ['HRP_SERVER_TOKEN', 'server', 'server-token', 'password', None, ''], ['HRP_MAP', 'server', 'map', 'text', None, ''], ['HRP_DOWNLOAD_URL', 'server', 'download-url', 'text', None, ''], ['HRP_BACKGROUND_THREADS', 'server', 'background-threads', 'number', (-1, 256), -1], ['HRP_REPLICATION_THREADS', 'server', 'replication-threads', 'number', (-1, 256), -1], ['HRP_PENDING_CONNECTIONS', 'server', 'pending-connections', 'number', (1, 4096), 32], ['HRP_PENDING_CONNECTIONS_PER_ADDRESS', 'server', 'pending-connections-per-address', 'number', (1, 4096), 4], ['HRP_MAX_DOWNLOADING', 'server', 'max-downloading', 'number', (0, 4096), 0], ['HRP_SLOW_PACKET_HANDLER_MS', 'server', 'slow-packet-handler-ms', 'number', (1, 60000), 10], ['HRP_SLOW_SCRIPT_MS', 'server', 'slow-script-ms', 'number', (1, 60000), 50], ['HRP_MOD_AUTORESPAWN', 'server', 'mod.autoRespawn', 'checkbox', None, 'true'], ['HRP_MOD_GEARTRAITS', 'server', 'mod.gearTraits', 'checkbox', None, 'true'], ['HRP_MOD_BROOMSPEEDMULTIPLIER', 'server', 'mod.broomSpeedMultiplier', 'text', None, '1.0'], ['HRP_MOD_GEARSTATMULTIPLIER', 'server', 'mod.gearStatMultiplier', 'text', None, '1.0'], ['HRP_MOD_BROOMUPGRADETIER', 'server', 'mod.broomUpgradeTier', 'number', (0, 3), '0'], ['HRP_DB_HOST', 'db', 'host', 'text', None, '127.0.0.1'], ['HRP_DB_PORT', 'db', 'port', 'number', (1, 65535), 3306], ['HRP_DB_DATABASE', 'db', 'database', 'text', None, 'hogwartsrp'], ['HRP_DB_USER', 'db', 'user', 'text', None, 'hogwartsrp'], ['HRP_DB_PASSWORD', 'db', 'password', 'password', None, ''], ['HRP_DB_CONNECTIONLIMIT', 'db', 'connectionLimit', 'number', (1, 256), 10], ['HRP_DB_CONNECTTIMEOUT', 'db', 'connectTimeout', 'number', (100, 120000), 10000], ['HRP_DB_QUEUELIMIT', 'db', 'queueLimit', 'number', (0, 100000), 0]]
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
    state=read(base/'.hrp-panel-state.json')
    next_state={}
    for e,target,key,kind,bounds,default in SPEC:
        raw=env.get(e)
        if raw is None or raw.startswith('{{'): fail('Missing AMP setting: '+e)
        panel=convert(raw,kind,bounds,key)
        fallback=convert(default,kind,bounds,key)
        current=get(configs[target],key,fallback)
        # On migration, preserve existing values when panel still has defaults.
        # On subsequent starts, apply changes relative to the last panel snapshot.
        fingerprint=hashlib.sha256(panel.encode()).hexdigest() if kind=='password' else panel
        changed=(fingerprint!=state[e]) if e in state else (panel!=fallback)
        if target=='server' and key in ('host','port','maxplayers') or changed:
            if kind!='password' or panel: current=panel
        if current=='' and target=='db' and key in ('database','user'): current=fallback
        put(configs[target],key,convert(current,kind,bounds,key))
        # Never persist raw secrets in the panel snapshot.
        next_state[e]=fingerprint
    s,d=configs['server'],configs['db']; d.setdefault('enabled',True)
    if not s['password']: s['password']=secrets.token_urlsafe(24)
    if not s.get('package-secret') and not s.get('server-token'): s['package-secret']=secrets.token_hex(32)
    if d['enabled'] is not True: fail('Foundations database must be enabled')
    if not all(d.get(k) for k in ('host','database','user','password')): fail('Database credentials missing: configure Hogwarts - Database in AMP; use a dedicated schema and account')
    if s['password']==d['password']: fail('Game and database passwords match: rotate database credentials and set a different game password')
    if s['port']==d['port']: fail('Game and database ports must differ')
    if probe:
        try:
            with socket.create_connection((d['host'],d['port']),timeout=5): pass
        except OSError: fail('Database TCP endpoint unreachable')
        for typ in (socket.SOCK_STREAM,socket.SOCK_DGRAM):
            try:
                with socket.socket(socket.AF_INET,typ) as sock: sock.bind((s['host'],s['port']))
            except OSError: fail('Game bind address or port unavailable')
    paths['state']=base/'.hrp-panel-state.json'
    configs['state']=next_state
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
