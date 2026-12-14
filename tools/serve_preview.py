"""Serve only the independent official web build on loopback."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import mimetypes,secrets

root=Path(__file__).resolve().parents[1]/"build/single-screen"
prefix='/'+secrets.token_hex(24)+'/'
files=('index.html','gbstudio.json','css/style.css','js/script.js','js/debugger.js','js/binjgb.js','js/binjgb.wasm','rom/backyard-kingdom.gbc')
class Player(BaseHTTPRequestHandler):
    def do_GET(self):
        path=urlsplit(self.path).path
        if self.headers.get('Host')!=host or not path.startswith(prefix):
            self.send_error(404);return
        item=path[len(prefix):] or 'index.html'
        p=root/item
        if item not in files or not p.is_file() or p.resolve()!=p:
            self.send_error(404);return
        data=p.read_bytes()
        self.send_response(200)
        self.send_header('Content-Type',mimetypes.guess_type(item)[0] or 'application/octet-stream')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        self.wfile.write(data)
    def log_message(self,*args):pass
if __name__=='__main__':
    assert all((root/item).is_file() for item in files)
    with ThreadingHTTPServer(('127.0.0.1',0),Player) as httpd:
        host='127.0.0.1:'+str(httpd.server_port)
        print('http://'+host+prefix,flush=True)
        httpd.serve_forever()
