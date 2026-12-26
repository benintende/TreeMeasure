#!/usr/bin/env python3
"""Serve TreeMeasure to an iPhone on the same Wi-Fi. Stop with Ctrl+C.

Safari only gives a page the camera and tilt sensor over https, so this makes a
temporary self-signed certificate. Only index.html and LICENSE are served.
"""
import http.server, pathlib, socket, ssl, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
PORT = 8443
FILES = {"/": ("index.html", "text/html; charset=utf-8"),
         "/index.html": ("index.html", "text/html; charset=utf-8"),
         "/LICENSE": ("LICENSE", "text/plain; charset=utf-8")}

def lan_ip():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("192.0.2.1", 9))  # sends nothing; just picks the network interface
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"

class Handler(http.server.BaseHTTPRequestHandler):
    timeout = 15
    def do_GET(self):
        hit = FILES.get(self.path.split("?")[0])
        if not hit:
            return self.send_error(404)
        body = (HERE / hit[0]).read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", hit[1])
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True
    def finish_request(self, request, client_address):  # TLS handshake in the worker thread
        request.settimeout(15)
        with ctx.wrap_socket(request, server_side=True) as tls:
            self.RequestHandlerClass(tls, client_address, self)
    def handle_error(self, request, client_address):
        pass  # phones drop connections while showing the certificate warning

local = "--local" in sys.argv
ip = "127.0.0.1" if local else lan_ip()
with tempfile.TemporaryDirectory() as tmp:
    cert, key, conf = (f"{tmp}/{n}" for n in ("cert.pem", "key.pem", "c.cnf"))
    pathlib.Path(conf).write_text(
        "[req]\ndistinguished_name=dn\nx509_extensions=ext\nprompt=no\n"
        "[dn]\nCN=TreeMeasure local\n"
        f"[ext]\nsubjectAltName=IP:{ip}\nextendedKeyUsage=serverAuth\n")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "30",
                    "-config", conf, "-keyout", key, "-out", cert], check=True, stderr=subprocess.DEVNULL)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(cert, key)
server = Server((ip, PORT), Handler)
print(f"Open this in Safari on the iPhone (same Wi-Fi):\n\n    https://{ip}:{PORT}\n\nStop with Ctrl+C.", flush=True)
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
