import http.client
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
import serve

class PreviewServerTest(unittest.TestCase):
    def test_repeated_conditional_requests_return_full_content(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(serve, "SITE", Path(tmp)):
            (Path(tmp) / "kuran.html").write_text("<main>test fixture</main>", encoding="utf-8")
            with ThreadingHTTPServer(("127.0.0.1", 0), serve.Handler) as server:
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    for method, headers in [
                        ("GET", {}),
                        ("GET", {"If-Modified-Since": "Wed, 31 Dec 2099 23:59:59 GMT", "If-None-Match": "*"}),
                        ("HEAD", {"If-Modified-Since": "Wed, 31 Dec 2099 23:59:59 GMT"}),
                    ]:
                        con = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                        try:
                            con.request(method, "/kuran", headers=headers)
                            response = con.getresponse()
                            self.assertEqual(response.status, 200)
                            self.assertEqual(response.getheader("Cache-Control"), "no-store")
                            self.assertEqual(response.read(), b"<main>test fixture</main>" if method == "GET" else b"")
                        finally:
                            con.close()
                finally:
                    server.shutdown()
                    thread.join(timeout=5)

if __name__ == "__main__":
    unittest.main()
