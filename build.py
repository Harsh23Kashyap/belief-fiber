import base64,hashlib,re
from pathlib import Path
p=Path(__file__).resolve().parent
w=p/'website';raw=(p/'src/app.js').read_bytes();h=hashlib.sha256(raw).digest();name='app.'+h.hex()[:16]+'.js'
for f in w.glob('app.*.js'):f.unlink()
(w/name).write_bytes(raw)
s=(w/'index.html').read_text();s=re.sub(r'<script src="app[^\"]*"[^>]*></script>',f'<script src="{name}" integrity="sha256-{base64.b64encode(h).decode()}" defer></script>',s);(w/'index.html').write_text(s)
(w/'study.json').write_bytes((p/'results/study.json').read_bytes())
(w/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Evidence page not found</title><h1>That evidence page does not exist.</h1><p><a href="/belief-fiber/">Return to Belief Fiber</a></p></html>')
print(name)
