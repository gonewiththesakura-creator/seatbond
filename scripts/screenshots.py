import json
import os
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[2]
tempfile.tempdir = str(root/'tools/tmp')
os.environ['TMP'] = os.environ['TEMP'] = tempfile.tempdir
accounts = json.loads((root/'seatbond/accounts.json').read_text(encoding='utf-8'))
base = 'http://127.0.0.1:18888/r/'+accounts['deployer']+'/seatbond'
out = root/'seatbond/docs/screens'
out.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                                headless=True, args=['--disable-crash-reporter'])
    page = browser.new_page(viewport={'width':1440,'height':1050}, device_scale_factor=1)
    for name, route in [('home',''),('event',':event/1'),('upcoming',':event/2'),('passport',':person/'+accounts['guest1'])]:
        page.goto(base+route, wait_until='networkidle')
        page.screenshot(path=str(out/(name+'.png')), full_page=True)
        print(name+': '+page.title())
    browser.close()
