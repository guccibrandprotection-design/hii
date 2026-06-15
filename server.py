import http.server
import socketserver
import json
import os

PORT = 8000
DB_FILE = 'database.json'

class SuterStockHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/assets':
            assets = {}
            if os.path.exists(DB_FILE):
                try:
                    with open(DB_FILE, 'r', encoding='utf-8') as f:
                        assets = json.load(f)
                except Exception as e:
                    print("Error reading database.json:", e)
            
            response_data = json.dumps(assets, ensure_ascii=False).encode('utf-8')
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Content-Length', str(len(response_data)))
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            self.wfile.write(response_data)
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/api/assets':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                payload = json.loads(post_data.decode('utf-8'))
                action = payload.get('action', 'save')
                
                assets = {}
                if os.path.exists(DB_FILE):
                    try:
                        with open(DB_FILE, 'r', encoding='utf-8') as f:
                            assets = json.load(f)
                    except Exception as e:
                        print("Error reading database.json:", e)
                
                if action == 'delete':
                    asset_id = payload.get('id')
                    if asset_id in assets:
                        del assets[asset_id]
                        with open(DB_FILE, 'w', encoding='utf-8') as f:
                            json.dump(assets, f, ensure_ascii=False, indent=2)
                    response_data = json.dumps({"status": "success"}).encode('utf-8')
                else:
                    asset = payload.get('asset')
                    if asset and 'id' in asset:
                        assets[asset['id']] = asset
                        with open(DB_FILE, 'w', encoding='utf-8') as f:
                            json.dump(assets, f, ensure_ascii=False, indent=2)
                    response_data = json.dumps({"status": "success", "id": asset.get('id') if asset else None}).encode('utf-8')
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Content-Length', str(len(response_data)))
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(response_data)
            except Exception as e:
                print("POST error:", e)
                err_data = json.dumps({"status": "error", "message": str(e)}).encode('utf-8')
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Content-Length', str(len(err_data)))
                self.end_headers()
                self.wfile.write(err_data)
        else:
            self.send_response(404)
            self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), SuterStockHandler) as httpd:
        print(f"Suter-Stock Backend Server running on port {PORT}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
