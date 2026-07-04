import os
import sys
import mimetypes
from http.server import BaseHTTPRequestHandler, HTTPServer

# Comments against left margin
# 1. Setup logging for windowless mode (pythonw)
current_dir = os.path.dirname(os.path.abspath(__file__))
log_file = os.path.join(current_dir, "server_log.txt")
sys.stdout = open(log_file, "a", buffering=1)
sys.stderr = sys.stdout

# Define root paths relative to file location
# Go up 2 levels from 'server' to get to 'python'
python_root = os.path.dirname(os.path.dirname(current_dir))

if python_root not in sys.path:
    sys.path.insert(0, python_root)

# Define project_root (.../Macros/CW) and macros_root (.../Macros)
project_root = os.path.dirname(python_root)
macros_root = os.path.dirname(project_root)
WEB_DIR = os.path.join(python_root, "web", "MysteryLocator")

# Path to debug log folder sitting in the Macros folder
private_folder = os.path.join(macros_root, "CWprivate")
has_private_logic = False

if os.path.exists(private_folder):
    if private_folder not in sys.path:
        sys.path.append(private_folder)
    has_private_logic = True

# Import standard public logic
from app.server.adventure_public import handle_adventure_request

class CWHandler(BaseHTTPRequestHandler):

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_GET(self):
        try:
            # Determine if this is a private action request
            is_private_action = "action=adventure_private" in self.path

            # Route to Private Script
            if is_private_action and has_private_logic:
                import adventure_private
                # Use getattr to safely call the function
                func = getattr(adventure_private, 'handle_private_request', None)
                if func:
                    func(self)
                else:
                    raise Exception("Function handle_private_request not found in adventure_private.py")
            
            # Route to Public Script
            elif self.path.startswith("/adventure"):
                handle_adventure_request(self)
                

            # Automatic root landing redirector
            elif self.path.lower() in ["/", "/cw", "/cw/"]:
                self.send_response(301)
                self.send_header("Location", "/cw/python/web/MysteryLocator/mystery.html")
                self.end_headers()
                return

# Route to Dynamic ClanWallace (CW) Universal Shared Framework File Engine
            elif self.path.lower().startswith("/cw/"):
                # 1. Cleanly isolate the requested file path string from active URL query blocks
                url_clean = self.path.split('?', 1)[0]
                
                # 2. Strip out the virtual route prefix case-insensitively
                # Example: "/cw/python/web/MysteryLocator/mystery.html" -> "python/web/MysteryLocator/mystery.html"
                relative_url_path = url_clean[4:] 
                
                # 3. CRITICAL: Convert browser forward slashes (/) to Windows backslashes (\)
                relative_file_path = relative_url_path.replace('/', os.sep)
                
                # 4. Explicitly align the absolute lookup target path straight to your project build directory root
                # project_root points dynamically right at your "C:\GSAK\CWnew\Macros\CW" local directory
                target_file_path = os.path.abspath(os.path.join(project_root, relative_file_path))
                
                # Strict Security Sandboxing Validation Check
                web_sandbox_root = os.path.abspath(project_root)
                if not target_file_path.startswith(web_sandbox_root):
                    self.send_response(403)
                    self.end_headers()
                    self.wfile.write(b'{"error": "Forbidden Access outside macro distribution directory"}')
                    return

                # Read and stream the data asset down to your browser canvas frame layout
                if os.path.exists(target_file_path) and os.path.isfile(target_file_path):
                    self.send_response(200)
                    mime_type, _ = mimetypes.guess_type(target_file_path)
                    
                    # Apply specific header allocations based on file mime categories
                    if mime_type:
                        if "text/" in mime_type or "javascript" in mime_type:
                            self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
                        else:
                            self.send_header("Content-Type", mime_type)
                    self.end_headers()
                    
                    with open(target_file_path, 'rb') as f:
                        self.wfile.write(f.read())
                else:
                    # Let's send a descriptive message so you can see exactly where Python is looking
                    self.send_response(404)
                    self.end_headers()
                    error_payload = f'{{"error": "File Not Found", "debug_attempted_path": "{target_file_path.replace(os.sep, "/")}"}}'
                    self.wfile.write(error_payload.encode('utf-8'))
                return

                
            elif self.path == "/hello":
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(b'{"message": "Hello from CW server"}')
                
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'{"error": "Not Found"}')

        except Exception as e:
            # Log the actual error to server_log.txt
            import traceback
            print("--- SERVER CRASH ERROR ---")
            traceback.print_exc() 
            print("--------------------------")
            
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            err_msg = f'{{"error": "Internal Server Error", "details": "{str(e)}"}}'
            self.wfile.write(err_msg.encode())

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 49752
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, CWHandler)
    print(f"CW server starting on http://127.0.0.1:{port}")
    
    try:
        httpd.serve_forever()
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        httpd.server_close()
