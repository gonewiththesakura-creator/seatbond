"""Build the unmodified Onyx toolchain; keep all transient files in workspace."""
import os
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
tools = root/'tools'
tools.mkdir(exist_ok=True)
for name in ['cache','tmp','gnohome']:
    (tools/name).mkdir(exist_ok=True)
source = tools/'gno-src'
if not source.exists():
    subprocess.run(['git','clone','--depth','1','--branch','v1.8.1-rc.1',
                    'https://github.com/gnolang/gno.git',str(source)],check=True)
commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
if commit != '296f29ac3a70e2110bdc84c0975aa43625b31132':
    raise SystemExit('Unexpected toolchain commit; refusing to overwrite binaries.')
env=os.environ.copy()
env.update(GOCACHE=str(tools/'cache'),GOTMPDIR=str(tools/'tmp'),
           TMP=str(tools/'tmp'),TEMP=str(tools/'tmp'),GOBIN=str(tools),
           GNOHOME=str(tools/'gnohome'),GOTOOLCHAIN='local')
subprocess.run(['go','install','./gnovm/cmd/gno','./gno.land/cmd/gnokey'],cwd=source,env=env,check=True)
subprocess.run(['go','install','.'],cwd=source/'contribs/gnodev',env=env,check=True)
print('Built Onyx v1.8.1-rc.1 tools.')
