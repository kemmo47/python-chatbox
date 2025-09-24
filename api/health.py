from http.server import BaseHTTPRequestHandler
import json
import os

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        # Check environment variables
        env_status = {
            "GEMINI_API_KEY": "✓" if os.getenv("GEMINI_API_KEY") else "✗",
            "GEMINI_TEMPERATURE": os.getenv("GEMINI_TEMPERATURE", "0.2")
        }
        
        response = {
            "status": "healthy",
            "service": "Oikura Chatbot API",
            "environment": env_status,
            "python_version": "3.9+",
            "runtime": "Vercel Functions"
        }
        
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode('utf-8'))