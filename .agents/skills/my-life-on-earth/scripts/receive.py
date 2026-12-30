"""One-use local paste form for a private plain-text answer."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import secrets

def receive(destination):
    token='/'+secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def valid(self):
            return self.path==token and self.headers.get('Host')==host
        def page(self,body):
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Security-Policy',"default-src 'none'; form-action 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body.encode())
        def do_GET(self):
            if not self.valid():return self.send_error(404)
            self.page('<h1>My Life on Earth · Local import</h1><form method="post" autocomplete="off"><label>Private response<textarea name="answer" rows="16" cols="72"></textarea></label><button>Save locally</button></form>')
        def do_POST(self):
            if not self.valid() or self.headers.get('Origin')!='http://'+host:return self.send_error(403)
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<=2000000:return self.send_error(413)
            answer=parse_qs(self.rfile.read(n).decode()).get('answer',[''])[0].strip()
            if not answer:return self.send_error(400)
            with destination.open('x',encoding='utf8') as f:f.write(answer)
            self.page('Saved locally')
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        print('http://'+host+token,flush=True)
        server.timeout=300
        server.handle_timeout=lambda:setattr(server,"expired",True)
        while not destination.exists():
            server.handle_request()
            if not destination.exists() and getattr(server,'expired',False):break
