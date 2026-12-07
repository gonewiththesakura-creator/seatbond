"""Read-only verification of public Onyx deployment evidence; no wallet access."""
import base64
import hashlib
import json
import re
import tomllib
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

project = Path(__file__).resolve().parents[1]
rpc = 'https://rpc.onyx.testnets.gno.land:443'
accounts = json.loads((project/'accounts.json').read_text(encoding='utf-8'))
realm = 'gno.land/r/'+accounts['deployer']+'/seatbond'


def get(path):
    with urllib.request.urlopen(rpc+path, timeout=30) as response:
        return json.load(response)['result']


def query(path, data=''):
    params = urllib.parse.urlencode({'path': json.dumps(path), 'data': '0x'+data.encode().hex()})
    response = get('/abci_query?'+params)['response']['ResponseBase']
    if response.get('Error'):
        raise RuntimeError('Public query failed: '+path)
    return base64.b64decode(response['Data']).decode()


assert get('/status')['node_info']['network'] == 'onyx-1'
records = json.loads((project/'docs/onyx-transactions.json').read_text(encoding='utf-8'))
assert len(records) == 12, 'Expected all twelve successful demo transactions'
verified = []
for record in records:
    assert record['chain_id'] == 'onyx-1'
    height = record['height']
    txs = get('/block?height='+str(height))['block']['data']['txs']
    hashes = [base64.b64encode(hashlib.sha256(base64.b64decode(tx)).digest()).decode() for tx in txs]
    index = hashes.index(record['hash'])
    receipt = get('/block_results?height='+str(height))['results']['deliver_tx'][index]
    assert not receipt['ResponseBase'].get('Error'), record['label']
    assert receipt == record['receipt'], 'Receipt changed'
    verified.append({'label': record['label'], 'height': height, 'hash': record['hash'],
                     'hex': base64.b64decode(record['hash']).hex().upper(),
                     'receipt_url': rpc+'/block_results?height='+str(height)})

sources = {}
for name in ['seatbond.gno', 'render.gno']:
    deployed = query('vm/qfile', realm+'/'+name)
    local = (project/name).read_text(encoding='utf-8')
    assert deployed == local, 'Deployed source differs: '+name
    sources[name] = hashlib.sha256(local.encode()).hexdigest()
module = tomllib.loads(query('vm/qfile', realm+'/gnomod.toml'))
local_module = tomllib.loads((project/'gnomod.toml').read_text(encoding='utf-8'))
assert all(module[key] == value for key, value in local_module.items())
assert module['addpkg']['height'] == records[0]['height']
metadata = json.loads(query('vm/qpkgmeta_json', realm))
assert metadata['status'] == 'live'

balances = {}
for name, address in accounts.items():
    coins = json.loads(query('bank/balances/'+address))
    match = re.fullmatch(r'(\d+)ugnot', coins)
    assert match, 'Unexpected denomination: '+name
    balances[name] = {'address': address, 'ugnot': int(match.group(1))}

reveal = next(r for r in records if r['label'] == 'Reveal deployer')
transfers = [e for e in reveal['receipt']['ResponseBase']['Events']
             if e.get('@type') == '/bank.TransferEvent']
for guest in ['guest1', 'guest2']:
    amount = sum(int(e['coins'].removesuffix('ugnot')) for e in transfers
                 if e['to'] == accounts[guest])
    assert amount == 1500000, 'Incorrect deposit refund plus split reward: '+guest
assert not any(e['to'] == accounts['guest3'] for e in transfers)
escrow_address = transfers[0]['from']
assert all(e['from'] == escrow_address for e in transfers)
escrow_coins = json.loads(query('bank/balances/'+escrow_address))
assert escrow_coins == '', 'Demo escrow should be empty after settlement'

evidence = {'verified_at_utc': datetime.now(timezone.utc).isoformat(), 'chain_id': 'onyx-1',
            'realm': realm, 'package_metadata': metadata, 'source_sha256': sources,
            'module_publication_metadata': module['addpkg'], 'transactions': verified,
            'reveal_transfers': transfers, 'balances': balances,
            'escrow': {'address': escrow_address, 'ugnot': 0},
            'initial_funding_ugnot': 100000000,
            'net_protocol_cost_ugnot': 100000000-sum(b['ugnot'] for b in balances.values())}
(project/'docs/onyx-verification.json').write_text(json.dumps(evidence, indent=2)+'\n', encoding='utf-8')
print('Verified 12 successful transactions, deployed sources and two 1.5 GNOT payouts.')
for name, item in balances.items():
    print(name+': '+str(item['ugnot'])+'ugnot')
