#!/usr/bin/env python3
"""Run as the instance's filesystem owner, never root. Discord bot optional."""
import argparse, hashlib, json, os, pathlib, re, secrets, time

def issue(base, cfg, host, kind, discord_id=''):
    if not re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}',host): raise ValueError('Invalid verified host account ID')
    if host in cfg['deny'].split(','): raise ValueError('Access denied')
    if kind=='manual' and (cfg['mode'] not in ('manual','hybrid') or host not in cfg['allow'].split(',')): raise ValueError('Not manually approved')
    if kind=='discord' and cfg['mode'] not in ('discord','hybrid'): raise ValueError('Discord access disabled')
    if not re.fullmatch(r'[A-Za-z0-9.-]+:[0-9]{1,5}',cfg['address']): raise ValueError('Invalid join address')
    directory=base/'data/alrp-tickets'; directory.mkdir(mode=0o700,exist_ok=True)
    if directory.is_symlink() or directory.stat().st_mode & 0o077: raise ValueError('Ticket directory must be private')
    for old in directory.iterdir():
        if re.fullmatch(r'[a-f0-9]{64}(\.used)?',old.name) and not old.is_symlink() and time.time()-old.stat().st_mtime>600: old.unlink(missing_ok=True)
    token=secrets.token_urlsafe(32); digest=hashlib.sha256(token.encode()).hexdigest()
    with (directory/digest).open('x') as f: json.dump({'host':host,'kind':kind,'discord':discord_id,'expires':int(time.time()*1000)+120000},f)
    return 'hogwartsmp://'+cfg['address']+'?ticket='+token

def main():
    os.umask(0o077)
    if os.geteuid()==0: raise SystemExit('Do not run as root')
    p=argparse.ArgumentParser(); p.add_argument('--server',type=pathlib.Path,required=True); p.add_argument('action',choices=['bot','manual']); p.add_argument('host',nargs='?'); a=p.parse_args(); base=a.server.resolve()
    def config(): return json.loads((base/'data/alrp-access.json').read_text())
    cfg=config()
    if a.action=='manual': print(issue(base,cfg,a.host or '', 'manual')); return
    import discord
    from discord import app_commands
    if cfg['mode'] not in ('discord','hybrid'): raise SystemExit('Discord access disabled')
    guild=discord.Object(id=int(cfg['guild']))
    class Client(discord.Client):
        async def setup_hook(self): await tree.sync(guild=guild)
    client=Client(intents=discord.Intents.default()); tree=app_commands.CommandTree(client)
    @tree.command(name='verify',description='Get a private Arcane Legacy join ticket',guild=guild)
    @app_commands.checks.cooldown(1,30,key=lambda i:i.user.id)
    async def verify(i:discord.Interaction,host_account_id:str):
        c=config()
        if str(i.guild_id)!=c['guild'] or not isinstance(i.user,discord.Member) or int(c['role']) not in [r.id for r in i.user.roles]:
            await i.response.send_message('Whitelist role required.',ephemeral=True); return
        try: link=issue(base,c,host_account_id,'discord',str(i.user.id))
        except (ValueError,OSError): await i.response.send_message('Ticket could not be issued.',ephemeral=True); return
        await i.response.send_message('Private link (120 seconds, one use):\n'+link+'\nDo not share this link.',ephemeral=True)
    @tree.error
    async def error(i,exc):
        if not i.response.is_done(): await i.response.send_message('Request unavailable; retry later.',ephemeral=True)
    client.run(cfg['token'],log_handler=None)
if __name__=='__main__': main()
