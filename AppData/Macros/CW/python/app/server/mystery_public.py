# python/app/server/mystery_public.py

import os
import mimetypes

# Resolve the file path structure cleanly relative to this script
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.dirname(SCRIPT_DIR)
PYTHON_ROOT = os.path.dirname(SERVER_DIR)
WEB_DIR = os.path.join(PYTHON_ROOT, 'web', 'MysteryLocator')

def handle_mystery_request(handler):
# Clean and normalize the request path to match files in web/MysteryLocator
  request_path = handler.path
  
# Remove query strings if any are passed
  if '?' in request_path:
    request_path = request_path.split('?', 1)[0]
    
# Strip the base endpoint prefix to map directly to the local directory
  relative_file = request_path.replace('/MysteryLocator', '').lstrip('/')
  
# Default to serve an index file if the base path is called directly
  if relative_file == '':
    relative_file = 'mystery.html'
    
  target_file_path = os.path.abspath(os.path.join(WEB_DIR, relative_file))
  
# Security: Prevent path traversal attacks out of the web directory
  if not target_file_path.startswith(WEB_DIR):
    handler.send_response(403)
    handler.end_headers()
    handler.wfile.write(b'{"error": "Forbidden Access Outside Web Sandbox"}')
    return

# Check if the requested asset actually exists on disk
  if os.path.exists(target_file_path) and os.path.isfile(target_file_path):
    handler.send_response(200)
    
# Dynamically look up the proper content type header (HTML, JS, CSS, JSON, etc.)
    mime_type, _ = mimetypes.guess_type(target_file_path)
    if mime_type:
      handler.send_header("Content-Type", f"{mime_type}; charset=utf-8")
    handler.end_headers()
    
# Stream the raw file directly down to the browser client interface
    with open(target_file_path, 'rb') as f:
      handler.wfile.write(f.read())
  else:
    handler.send_response(404)
    handler.end_headers()
    handler.wfile.write(b'{"error": "Mystery File Asset Not Found"}')
