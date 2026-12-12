"""Local-only HelpDesk demonstration. All ticket records are synthetic."""
import argparse
import hashlib
import html
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

TICKETS = ({'id': 14, 'title': 'Printer maintenance', 'status': 'open'},
           {'id': 15, 'title': 'Software update', 'status': 'closed'})


def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def validate_status(value):
    if value not in ('all', 'open', 'closed'):
        raise ValueError('Invalid status')
    return value


class Handler(BaseHTTPRequestHandler):
    server_version = "HelpDeskLab"
    sys_version = ""

    def respond(self, status, body, content_type):
        raw = body.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        route = urlsplit(self.path)
        if route.path == '/':
            self.respond(200, '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>HelpDesk</title></head><body><h1>HelpDesk demonstration</h1><p>Synthetic records only.</p><a href="/tickets?status=open">Open tickets</a> <a href="/tickets?status=closed">Closed tickets</a> <a href="/health">Health</a></body></html>', 'text/html; charset=utf-8')
        elif route.path == '/tickets':
            try:
                status = validate_status(parse_qs(route.query).get('status', ['all'])[0])
            except ValueError:
                self.respond(400, 'Invalid status', 'text/plain; charset=utf-8')
                return
            items = [t for t in TICKETS if status == 'all' or t['status'] == status]
            rows = ''.join('<li>' + html.escape(t['title']) + ' (' + html.escape(t['status']) + ')</li>' for t in items)
            body = '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Tickets</title></head><body><h1>Tickets</h1><ul>' + rows + '</ul><p>Record checksum: ' + digest(json.dumps(items, sort_keys=True)) + '</p><a href="/">Home</a></body></html>'
            self.respond(200, body, 'text/html; charset=utf-8')
        elif route.path == '/health':
            self.respond(200, '{"status":"ok"}', 'application/json; charset=utf-8')
        elif route.path == '/robots.txt':
            self.respond(200, 'User-agent: *\nAllow: /\n', 'text/plain; charset=utf-8')
        elif route.path == '/favicon.ico':
            self.respond(204, '', 'image/x-icon')
        else:
            self.respond(404, 'Not found', 'text/plain; charset=utf-8')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--port', type=int, default=8092)
    args = p.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        server.serve_forever()


if __name__ == '__main__':
    main()
