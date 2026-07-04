# cors_test.py
from http.server import BaseHTTPRequestHandler, HTTPServer

class CWHandler(BaseHTTPRequestHandler):
    def _set_headers(self):
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        # CORS header to allow requests from any origin
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

    def do_GET(self):
        if self.path == "/hello":
            self._set_headers()
            self.wfile.write(b'{"message": "Hello from CW server"}')
        else:
            self.send_response(404)
            self.end_headers()

PORT = 49753
server = HTTPServer(("127.0.0.1", PORT), CWHandler)
print(f"CW server running on http://127.0.0.1:{PORT}")
server.serve_forever()
