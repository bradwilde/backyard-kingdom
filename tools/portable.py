"""Bundle the official web export and the exact tested ROM for offline play."""
from pathlib import Path
from base64 import b64encode
import json

build = Path(__file__).resolve().parents[1]/'build'
web = build/'single-screen'
js = web/'js'
page = (web/'index.html').read_text()
css = (web/'css/style.css').read_text()
config = json.loads((web/'gbstudio.json').read_text())
rom = (build/'Backyard Kingdom.gbc').read_bytes()
def inline(b):
    return 'Uint8Array.from(atob("'+b64encode(b).decode()+'"),c=>c.charCodeAt(0))'
runtime=(js/'script.js').read_text()
def change(before,after):
    global runtime
    assert runtime.count(before)==1,before
    runtime=runtime.replace(before,after)
change('Binjgb();','Binjgb({wasmBinary:'+inline((js/'binjgb.wasm').read_bytes())+'});')
change('fetch("gbstudio.json")', 'Promise.resolve(new Response('+json.dumps(json.dumps(config))+'))')
change("await fetch(webConfig.rom)",'new Response('+inline(rom)+')')
# File URLs have different storage policies across browsers.
change('localStorage.getItem("extram")','(()=>{try{return localStorage.getItem("bk-arcade-v3-sram")}catch(e){return null}})()')
change('localStorage.setItem("extram", JSON.stringify(Array.from(extram)));',
       'try{localStorage.setItem("bk-arcade-v3-sram",JSON.stringify(Array.from(extram)))}catch(e){}')
page=page.replace('<link rel="stylesheet" href="css/style.css" />','<style>'+css+'</style>')
page=page.replace('</head>','''<style>
html{height:100%;background:#090b1d;color-scheme:dark}
body{min-height:100%;background:radial-gradient(ellipse at top,#292042,#090b1d 85%)!important}
#help{display:none}
@media (pointer:fine) and (min-height:440px) {
 #game {inset:0 0 68px; height:auto; align-items:center;justify-content:center}
 #game canvas {display:block; width:min(94vw,calc((100vh - 100px)*1.1111),960px);height:auto;max-width:unset;box-shadow:0 0 0 2px #574873,0 0 0 10px #0c0e23,0 25px 48px #08051680}
 #game:after {display:none}
 #help {position:fixed;display:flex;gap:4px 18px;bottom:0;padding:10px 8px;box-sizing:border-box;justify-content:center;flex-wrap:wrap;width:100%;background:#090b1d;font:14px/1.3 system-ui;color:#ffefd6}
 kbd{font:bold 14px/1.5 ui-monospace,monospace;color:#f9cf75;margin-right:4px}
}
</style></head>''')
page=page.replace('</body>','''<footer id="help"><span><kbd>← →</kbd> Hero / Move</span><span><kbd>↑ ↓</kbd> Mode / Climb</span><span><kbd>Z</kbd> Play / Jump</span><span><kbd>X</kbd> Back / Jump</span><span><kbd>Shift</kbd> Players</span><span><kbd>Enter</kbd> Start / Pause</span></footer></body>''')
for filename in ('binjgb.js','script.js','debugger.js'):
    script = runtime if filename=='script.js' else (js/filename).read_text()
    page=page.replace(f'<script src="js/{filename}"></script>','<script>'+script.replace('</script','<\\/script')+'</script>')
page+='\n<!--\n'+(js/'README.md').read_text()+'\n-->\n'
(build/'Play Backyard Kingdom.html').write_text(page)
