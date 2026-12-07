"""Create disposable testnet keys without ever emitting a mnemonic or password."""
import json
import re
import secrets
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
keyhome = root / '.gnokey'
keyhome.mkdir(exist_ok=True)
password_path = keyhome / 'pass.txt'
if password_path.exists():
    raise SystemExit('Keybase already initialized; refusing to overwrite credentials.')
password = secrets.token_urlsafe(32)
password_path.write_text(password, encoding='utf-8')
addresses = {}
for name in ['deployer', 'guest1', 'guest2', 'guest3']:
    # nobackup suppresses mnemonic at its source. Discard all creation output too.
    args = [str(root/'tools/gnokey.exe'), 'add', '-home', str(keyhome),
            '-insecure-password-stdin', '-nobackup', name]
    result = subprocess.run(args, input=password+'\n'+password+'\n', text=True,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if result.returncode:
        raise SystemExit('Key creation failed; inspect CLI configuration, not secret output.')
    result = subprocess.run([str(root/'tools/gnokey.exe'), 'list', '-home', str(keyhome)],
                            capture_output=True, text=True, check=True)
    match = re.search(r'\b'+name+r'\b[^\n]*?(g1[a-z0-9]{38})', result.stdout)
    if not match:
        raise SystemExit('Could not parse public address from key list.')
    addresses[name] = match.group(1)
    print(name + ': ' + addresses[name])
(root/'seatbond/accounts.json').write_text(json.dumps(addresses, indent=2)+'\n')
realm = 'gno.land/r/'+addresses['deployer']+'/seatbond'
for file in ['gnomod.toml', 'seatbond_test.gno']:
    p = root/'seatbond'/file
    p.write_text(re.sub(r'gno\.land/r/[^/\"]+/seatbond', realm, p.read_text(encoding='utf-8')),encoding='utf-8')
p = root/'deploy.md'
p.write_text('DEPLOYER_ADDRESS: '+addresses['deployer']+'\n\n'+
             '\n'.join(k.upper()+'_ADDRESS: '+v for k,v in addresses.items() if k!='deployer')+
             '\n\n'+p.read_text(encoding='utf-8'),encoding='utf-8')
