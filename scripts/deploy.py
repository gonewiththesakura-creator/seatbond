"""Identical addpkg + demo flow for local gnodev and Onyx. No faucet calls."""
import argparse
import base64
import hashlib
import json
import re
import secrets
import subprocess
import time
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--remote', default='https://rpc.onyx.testnets.gno.land:443')
parser.add_argument('--chain-id', default='onyx-1')
cfg = parser.parse_args()
accounts = json.loads((root/'seatbond/accounts.json').read_text(encoding='utf-8'))
realm = 'gno.land/r/'+accounts['deployer']+'/seatbond'
password = (root/'.gnokey/pass.txt').read_text(encoding='utf-8').strip()
rpc = cfg.remote.rstrip('/')
def get(path):
    with urllib.request.urlopen(rpc+path, timeout=30) as response:
        return json.load(response)
def chain_time():
    from datetime import datetime
    value = get('/status')['result']['sync_info']['latest_block_time']
    # nanosecond fractions are accepted after truncation to microseconds.
    value = re.sub(r'(\.\d{6})\d+', r'\1', value)
    return int(datetime.fromisoformat(value.replace('Z','+00:00')).timestamp())
actual = get('/status')['result']['node_info']['network']
if actual != cfg.chain_id:
    raise SystemExit('Chain ID mismatch; refusing to sign.')
if cfg.chain_id not in ('dev', 'onyx-1'):
    raise SystemExit('Only local dev and Onyx are supported.')
journal = root/'seatbond/docs'/('local-transactions.json' if cfg.chain_id=='dev' else 'onyx-transactions.json')
journal.parent.mkdir(exist_ok=True)
# Journal the initial stage too, so failed/partial runs cannot be repeated blindly.
if journal.exists():
    raise SystemExit('A deployment journal exists. Refusing to repeat payments; review it before retrying.')
records=[]
journal.write_text('[]\n')
def tx(kind, name, label, extra):
    args=[str(root/'tools/gnokey.exe'),'maketx',kind,'-home',str(root/'.gnokey'),
          '-insecure-password-stdin','-remote',rpc,'-chainid',cfg.chain_id,
          '-gas-fee','100000ugnot','-gas-wanted','100000000','-broadcast']
    if kind!='send': args+=['-max-deposit','50000000ugnot']
    result=subprocess.run(args+extra+[name], input=password+'\n',capture_output=True,text=True)
    output=result.stdout+'\n'+result.stderr
    if result.returncode:
        # These commands only sign transactions; they never export key material.
        print(output[-5000:])
        raise SystemExit('Transaction failed: '+label)
    match=re.search(r'(?:TX HASH|TxHash|tx hash|hash):\s*([A-Za-z0-9+/=]+)',output,re.I)
    if not match:
        print(output[-3000:]); raise SystemExit('Cannot parse transaction hash; stop to avoid duplicate transactions.')
    txhash=match.group(1)
    height_match=re.search(r'HEIGHT:\s*(\d+)', output)
    if not height_match:
        raise SystemExit('Missing committed height; stop before next transaction.')
    height=int(height_match.group(1))
    block=get('/block?height='+str(height))['result']['block']
    txs=block.get('data',{}).get('txs') or []
    index=next((i for i,raw in enumerate(txs) if base64.b64encode(hashlib.sha256(base64.b64decode(raw)).digest()).decode()==txhash), None)
    if index is None:
        raise SystemExit('Transaction hash not found in committed block.')
    results=get('/block_results?height='+str(height))['result']
    receipt=results['results']['deliver_tx'][index]
    if receipt['ResponseBase'].get('Error'):
        raise SystemExit('Committed transaction failed; inspect chain state.')
    records.append({'label':label,'chain_id':cfg.chain_id,'hash':txhash,'height':height,'receipt':receipt})
    journal.write_text(json.dumps(records,indent=2)+'\n')
    with (root/'deploy.md').open('a',encoding='utf-8') as f:
        f.write('\n- '+cfg.chain_id+' | '+label+' | `'+txhash+'`\n')
    print(label+': '+txhash,flush=True)
def call(name, fn, args, send=None):
    extra=['-pkgpath',realm,'-func',fn]
    for arg in args: extra+=['-args',str(arg)]
    if send: extra+=['-send',str(send)+'ugnot']
    tx('call',name,fn+' '+name,extra)
tx('addpkg','deployer','Deploy SeatBond',['-pkgpath',realm,'-pkgdir',str(root/'seatbond')])
for name in ['guest1','guest2','guest3']:
    tx('send','deployer','Fund '+name,['-to',accounts[name],'-send','60000000ugnot'])
n=chain_time(); deadline=n+50; start=n+55; end=n+95
code=secrets.token_urlsafe(24)  # Private attendance code generated in memory; published only by Reveal.
commit=hashlib.sha256(('1:'+code).encode()).hexdigest()
call('deployer','Create',[1,'Tavern Workshop: Show Up & Build','Three guests, two arrivals, one shared reward. Local or testnet demonstration.','Workshop room / community call',3,1000000,deadline,start,end,end+86400,'split',commit,len(code)])
for name in ['guest1','guest2','guest3']: call(name,'Join',[1],1000000)
def until(target):
    while chain_time()<target:
        time.sleep(2)
print('Waiting for check-in window...',flush=True); until(start)
for name in ['guest1','guest2']: call(name,'CheckIn',[1,hashlib.sha256(('1:'+code+':'+accounts[name]).encode()).hexdigest()])
print('Waiting for settlement...',flush=True); until(end)
call('deployer','Reveal',[1,code])
n=chain_time(); next_code=secrets.token_urlsafe(24); commit=hashlib.sha256(('2:'+next_code).encode()).hexdigest()
call('deployer','Create',[2,'Next Builders Office Hours','Bring a question, reserve a seat, and get your deposit back when you attend.','Community video room',12,1000000,n+86400,n+90000,n+93600,n+180000,'split',commit,len(next_code)])
private_dir=root/'.local'; private_dir.mkdir(exist_ok=True)
(private_dir/('upcoming-'+cfg.chain_id+'.json')).write_text(json.dumps({'event_id':2,'code':next_code}),encoding='utf-8')
print('Demo complete: '+realm,flush=True)
if cfg.chain_id=='onyx-1':
    url='https://onyx.testnets.gno.land/'+realm.removeprefix('gno.land/')
    with (root/'deploy.md').open('a') as f: f.write('\nDeployed gnoweb: '+url+'\n')
    p=root/'seatbond/README.md'
    if p.exists(): p.write_text(p.read_text(encoding='utf-8').replace('TESTNET_DEPLOYMENT_PENDING',url),encoding='utf-8')
