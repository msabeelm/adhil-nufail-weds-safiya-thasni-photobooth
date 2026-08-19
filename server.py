#!/usr/bin/env python3
"""
ADHIL & SANFIYA — WEDDING PHOTOBOOTH LOCAL SERVER & AUTO PHOTO SAVER
Automatically saves each unique captured photo from guests directly into 'saved_photos/'
"""

import http.server
import socketserver
import json
import base64
import os
import time
import hashlib

PORT = 8080
SAVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'saved_photos')
os.makedirs(SAVE_DIR, exist_ok=True)
saved_hashes = set()

class WeddingPhotoboothHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/api/save-photo':
            try:
                content_length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(body)
                
                image_data = data.get('dataUrl', '')
                if image_data.startswith('data:image'):
                    header, base64_str = image_data.split(',', 1)
                    file_bytes = base64.b64decode(base64_str)
                    
                    img_hash = hashlib.md5(file_bytes).hexdigest()
                    if img_hash not in saved_hashes:
                        saved_hashes.add(img_hash)
                        timestamp = data.get('timestamp', int(time.time() * 1000))
                        filename = f"guest_photo_{timestamp}.jpg"
                        file_path = os.path.join(SAVE_DIR, filename)
                        
                        with open(file_path, 'wb') as f:
                            f.write(file_bytes)
                        
                        print(f"✨ [AUTO-SAVED] Unique guest keepsake saved: {filename} ({len(file_bytes)} bytes)")
                
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps({'status': 'ok', 'saved': True}).encode('utf-8'))
                return
            except Exception as e:
                print(f"Error saving photo: {e}")
                self.send_response(500)
                self.end_headers()
                return
        
        self.send_response(404)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

if __name__ == '__main__':
    with socketserver.TCPServer(("", PORT), WeddingPhotoboothHandler) as httpd:
        print(f"=======================================================")
        print(f"💍 ADHIL & SANFIYA PHOTOBOOTH SERVER ACTIVE")
        print(f"👉 Local URL: http://localhost:{PORT}")
        print(f"📁 Photos automatically saved to: {SAVE_DIR}")
        print(f"👑 Host Vault Passcode: 0890")
        print(f"=======================================================")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopped.")
