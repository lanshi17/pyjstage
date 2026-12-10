#!/usr/bin/env python3
"""Exercise the public API against a loopback HTTP server.

This runs the real requests transport, the real URL builder, and the real
parser. It is deliberately not part of the unit suite: the unit tests mock
`requests.get` and must never touch the network.
"""
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / 'pyjstage' / 'test' / 'resources'
sys.path.insert(0, str(ROOT / 'pyjstage'))

os.environ['NO_PROXY'] = '127.0.0.1,localhost'
os.environ['no_proxy'] = '127.0.0.1,localhost'

from pyjstage.pyjstage import Pyjstage  # noqa: E402

FIXTURES = {2: 'list.xml', 3: 'search.xml'}
requests_seen = []


class FixtureHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        query = parse_qs(urlsplit(self.path).query)
        requests_seen.append(self.path)
        service = int(query['service'][0])
        body = (RESOURCES / FIXTURES[service]).read_bytes()
        self.send_response(200)
        self.send_header('Content-Type', 'application/xml; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def require(condition, message):
    if not condition:
        raise SystemExit(f'smoke: {message}')


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), FixtureHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        domain = f'http://127.0.0.1:{server.server_port}/do?'
        client = Pyjstage(domain=domain, timeout=5)

        search = client.search(issn='2186-6619', count=1)
        require(type(search).__name__ == 'SearchResult', 'search result type')
        require(search.servicecd == 3, 'search service code')
        require(len(search.entries) == 3, 'search entry count')
        require(search.entries[0].doi == '10.11249/jsbpjjpp.23.1_53', 'search DOI')
        require(
            search.entries[0].author['en'] == ['Satoshi Kato', 'Kenji Takaesu'],
            'search authors',
        )

        listing = client.list(issn='2186-6619')
        require(type(listing).__name__ == 'ListResult', 'list result type')
        require(listing.servicecd == 2, 'list service code')
        require(listing.entries[0].volume == 39, 'list volume')

        client.search(text=['統合失調症'], count=1)
        require(
            'text=%E7%B5%B1%E5%90%88%E5%A4%B1%E8%AA%BF%E7%97%87' in requests_seen[-1],
            'UTF-8 query encoding',
        )
        require(len(requests_seen) == 3, 'request count')
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)

    print('smoke: 3 loopback requests, parsed search and list fixtures')


if __name__ == '__main__':
    main()
