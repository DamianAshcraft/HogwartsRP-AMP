'use strict';
const fs=require('node:fs'); const path=require('node:path'); const crypto=require('node:crypto'); const https=require('node:https');
const Core=Imports.get('hmp-core'); const DB=Imports.get('hmp-mysql');
const config=JSON.parse(fs.readFileSync('data/alrp-access.json','utf8'));
const list=k=>new Set(config[k].split(',').filter(Boolean));
function role(id){return new Promise(resolve=>{const req=https.get({hostname:'discord.com',path:`/api/v10/guilds/${config.guild}/members/${id}`,headers:{Authorization:`Bot ${config.token}`},timeout:5000},res=>{let b='';res.on('data',x=>{b+=x;if(b.length>100000)req.destroy();});res.on('end',()=>{try{resolve(res.statusCode===200&&JSON.parse(b).roles.includes(config.role));}catch{resolve(false);}});res.on('error',()=>resolve(false));});req.on('timeout',()=>req.destroy());req.on('error',()=>resolve(false));});}
if(config.mode!=='open') Core.tickets.register({name:'alrp-access',resource:'alrp-access',priority:1000,async redeem({ticket,accountId}){
 if(!accountId||! /^[A-Za-z0-9_-]{43}$/.test(ticket)||list('deny').has(accountId))return null;
 const hash=crypto.createHash('sha256').update(ticket).digest('hex'); const file=path.join('data/alrp-tickets',hash); const claim=file+'.used';
 try{fs.renameSync(file,claim);}catch{return null;}
 try{const t=JSON.parse(fs.readFileSync(claim,'utf8')); if(t.host!==accountId||t.expires<Date.now())return null;
 const manual=['manual','hybrid'].includes(config.mode)&&list('allow').has(accountId)&&t.kind==='manual';
 const discord=['discord','hybrid'].includes(config.mode)&&t.kind==='discord'&&/^[0-9]{17,20}$/.test(t.discord)&&await role(t.discord);
 if(!manual&&!discord)return null;
 const ban=await DB.single("SELECT b.id FROM hmp_admin_bans b LEFT JOIN hmp_account_identities i ON i.account_id=b.account_id AND i.provider='host-account' WHERE b.revoked_at IS NULL AND (b.expires_at IS NULL OR b.expires_at>CURRENT_TIMESTAMP) AND ((b.provider='host-account' AND b.subject=?) OR i.subject=?) LIMIT 1",[accountId,accountId]);
 if(ban)return null; return {host:accountId};
 }catch{return null;}finally{try{fs.unlinkSync(claim);}catch{}}
}});
