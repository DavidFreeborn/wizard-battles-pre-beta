"""One-time migration of the published build. Never execute downloaded JS here."""
import base64, concurrent.futures, hashlib, json, time, urllib.request
from pathlib import Path
sites={"wizard":"https://wizard-battles-pre-beta.trustworthybarn4.chatgpt.site","sound":"https://wizard-battles-pre-beta-sound.trustworthybarn4.chatgpt.site","scenery":"https://wizard-battles-pre-beta-scenery.trustworthybarn4.chatgpt.site"}
def copy(item):
    name,(site,digest)=item
    dest=Path('dist')/name
    for attempt in range(5):
        try:
            with urllib.request.urlopen(sites[site]+'/'+name,timeout=55) as r:
                b=r.read()
            if hashlib.sha256(b).hexdigest()!=digest: raise ValueError('Content differs')
            break
        except Exception as e:
            print(name,e,flush=True)
            if attempt==4:raise
            time.sleep(2**attempt)
    if site!='wizard':
        b=base64.b64decode(b.split(b'"')[-2],validate=True)
        dest=dest.with_suffix('')
    if name=='main.js':
        # Replace split-host transport with native same-origin fetch.
        b=b[b.index("\"use strict\";(()=>{var hj=Object.create;var Wu=Object.defineProperty;var uj=Object.getOwnProper".encode()):].replace(b'await window.wbFetch(',b'await fetch(')
        # The build includes 512px normal and height maps only.
        old=b's.easy?256:s.name==="high"&&t<=96?1024:512'
        assert b.count(old)==1
        b=b.replace(old,b's.easy?256:512')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(b)
with concurrent.futures.ThreadPoolExecutor(8) as pool:
    list(pool.map(copy,json.loads(Path('release/checksums.json').read_text()).items()))
