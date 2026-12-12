import hashlib
import http.client
import os
import threading
import unittest
from http.server import ThreadingHTTPServer
from src.app import Handler, digest, validate_status

FIXED = os.environ.get('LAB_PHASE', 'fixed') == 'fixed'

class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, path):
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        try:
            conn.request('GET', path)
            res = conn.getresponse()
            return res.status, dict(res.getheaders()), res.read().decode()
        finally:
            conn.close()

    def test_health(self):
        self.assertEqual(self.request('/health')[0], 200)

    def test_filter(self):
        status, _, body = self.request('/tickets?status=open')
        self.assertEqual(status, 200)
        self.assertIn('Printer maintenance', body)
        self.assertNotIn('Software update', body)

    def test_invalid_status(self):
        self.assertEqual(self.request('/tickets?status=invalid')[0], 400)

    def test_missing_route(self):
        self.assertEqual(self.request('/no-such-route')[0], 404)

    def test_checksum(self):
        expected = hashlib.sha256(b'demo').hexdigest() if FIXED else hashlib.md5(b'demo', usedforsecurity=False).hexdigest()
        self.assertEqual(digest('demo'), expected)

    def test_security_headers(self):
        if not FIXED:
            self.skipTest('Headers are a planned baseline remediation')
        for path in ('/', '/tickets', '/health', '/no-such-route'):
            _, headers, _ = self.request(path)
            self.assertEqual(headers['X-Frame-Options'], 'DENY')
            self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
            self.assertEqual(headers['Cache-Control'], 'no-store')
            self.assertIn("frame-ancestors 'none'", headers['Content-Security-Policy'])

    def test_explicit_validation(self):
        if not FIXED:
            self.skipTest('Explicit validation is a planned remediation')
        with self.assertRaises(ValueError):
            validate_status('bad')

if __name__ == '__main__':
    unittest.main()
