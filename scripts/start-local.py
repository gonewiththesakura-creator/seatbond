import json
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
workspace = root/'tools/local-workspace'
workspace.mkdir(exist_ok=True)
(workspace/'gnomod.toml').write_text('module = "gno.land/r/dev/bootstrap"\ngno = "0.9"\n')
(workspace/'bootstrap.gno').write_text('package bootstrap\nfunc Render(path string) string { return "SeatBond local development" }\n')
accounts = json.loads((root/'seatbond/accounts.json').read_text(encoding='utf-8'))
env = os.environ.copy()
env['GNOHOME'] = str(root/'tools/gnohome')
args = [str(root/'tools/gnodev.exe'), 'local', '-home', str(root/'.gnokey'),
        '-deploy-key', accounts['deployer'], '-node-rpc-listener', '127.0.0.1:36657', '-web-listener', '127.0.0.1:18888', '-root', str(root/'tools/gno-src'), '-no-examples', '-no-watch', '-empty-blocks',
        '-add-account', accounts['deployer']+'=1000000000ugnot', str(workspace)]
process = subprocess.Popen(args, cwd=workspace, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in process.stdout:
    if 'mnemonic' in line.lower() or 'private' in line.lower():
        print('[sensitive tool output suppressed]', flush=True)
    elif 'nested package' not in line:
        print(line, end='', flush=True)
raise SystemExit(process.wait())
