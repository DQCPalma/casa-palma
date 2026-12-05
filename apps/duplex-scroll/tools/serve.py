# Servidor local da página, sem cache: o Chrome revalida cada ficheiro (304 se não mudou), por isso
# nunca mistura módulos de versões diferentes depois de uma alteração ao código.
#   python tools/serve.py [porta]        (por omissão 8731, só em 127.0.0.1)
import functools
import http.server
import os
import sys


class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()


root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8731
print(f'http://127.0.0.1:{port}/  ({root})', flush=True)
http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(NoCache, directory=root)).serve_forever()
