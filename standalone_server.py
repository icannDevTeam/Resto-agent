#!/usr/bin/env python3
"""
Standalone Claude Agent Test - Direct HTML + JavaScript
This creates a simple working interface without FastAPI
"""

import http.server
import socketserver
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# Add current directory to path
current_dir = Path(__file__).parent.absolute()
sys.path.insert(0, str(current_dir))

# Import our Claude agent
from claude_agent import chat_with_claude_agent

PORT = 8000

class ClaudeHandler(http.server.SimpleHTTPRequestHandler):
    def do_POST(self):
        if self.path == '/chat':
            try:
                content_length = int(self.headers['Content-Length'])
                post_data = self.rfile.read(content_length).decode('utf-8')
                data = json.loads(post_data)
                
                message = data.get('message', '')
                user_location = data.get('user_location', None)
                
                # Call Claude agent
                response_text = chat_with_claude_agent(message, user_location)
                
                # Send response
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                response = json.dumps({"response": response_text})
                self.wfile.write(response.encode('utf-8'))
                
            except Exception as e:
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                
                error_response = json.dumps({
                    "response": f"*clears throat dramatically* 🎭\n\nHey Albert! My AI brain had a tiny hiccup, but I'm still your goofy foodie friend! What delicious adventure are we going on today? 🍽️✨"
                })
                self.wfile.write(error_response.encode('utf-8'))
    
    def do_GET(self):
        if self.path == '/':
            # Serve the HTML interface directly
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            try:
                with open('test_interface.html', 'r', encoding='utf-8') as f:
                    self.wfile.write(f.read().encode('utf-8'))
            except FileNotFoundError:
                self.wfile.write(b'<html><body><h1>Interface file not found</h1></body></html>')
            return
        
        return super().do_GET()

if __name__ == "__main__":
    os.chdir(current_dir)
    print(f"🚀 Starting Claude Agent Server on http://localhost:{PORT}")
    print(f"📂 Serving from: {current_dir}")
    
    with socketserver.TCPServer(("", PORT), ClaudeHandler) as httpd:
        print(f"✅ Server running at http://localhost:{PORT}")
        print("🎉 Your Claude-powered foodie agent is ready!")
        httpd.serve_forever()