#!/usr/bin/env python3
"""
Simple web server for AI ChatBot that works in the browser
No Node.js required - just Python!
"""

import http.server
import socketserver
import json
import urllib.parse
import subprocess
import sys
import os
from pathlib import Path
import threading
import time

# Configuration
PORT = 8000
HTML_FILE = "browser-api.html"

class ChatBotHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=".", **kwargs)
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/':
            self.serve_file(HTML_FILE)
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            response = {
                "status": "healthy",
                "timestamp": time.time(),
                "messageCount": len(getattr(self.server, 'conversation_history', []))
            }
            self.wfile.write(json.dumps(response).encode())
        elif self.path == '/history':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            history = getattr(self.server, 'conversation_history', [])
            response = {
                "messageCount": len(history),
                "messages": history
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            super().do_GET()
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/chat':
            self.handle_chat()
        else:
            self.send_error(404)
    
    def do_OPTIONS(self):
        """Handle CORS preflight"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def serve_file(self, filename):
        """Serve a file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            self.send_response(200)
            if filename.endswith('.html'):
                self.send_header('Content-type', 'text/html')
            elif filename.endswith('.css'):
                self.send_header('Content-type', 'text/css')
            elif filename.endswith('.js'):
                self.send_header('Content-type', 'application/javascript')
            else:
                self.send_header('Content-type', 'text/plain')
            
            self.end_headers()
            self.wfile.write(content.encode())
        except FileNotFoundError:
            self.send_error(404, f"File not found: {filename}")
    
    def handle_chat(self):
        """Handle chat requests"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            message = data.get('message', '')
            auto_select = data.get('autoSelectModel', True)
            
            if not message:
                self.send_error(400, "Message is required")
                return
            
            # Add to conversation history
            if not hasattr(self.server, 'conversation_history'):
                self.server.conversation_history = []
            
            self.server.conversation_history.append({
                "role": "user",
                "content": message,
                "timestamp": time.time()
            })
            
            # Get response from chatbot
            response_data = self.get_chatbot_response(message, auto_select)
            
            # Add AI response to history
            self.server.conversation_history.append({
                "role": "assistant",
                "content": response_data["response"],
                "modelUsed": response_data["modelUsed"],
                "toolsUsed": response_data["toolsUsed"],
                "timestamp": time.time()
            })
            
            # Send response
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode())
            
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            error_response = {
                "error": str(e),
                "response": f"❌ Error: {str(e)}\n\nPlease check:\n1. Python dependencies are installed\n2. Ollama is running\n3. Required models are available"
            }
            self.wfile.write(json.dumps(error_response).encode())
    
    def get_chatbot_response(self, message, auto_select=True):
        """Get response from the intelligent chatbot"""
        try:
            # Try to use the intelligent chatbot
            cmd = [sys.executable, 'chatbot_intelligent.py', '--query', message]
            if not auto_select:
                cmd.append('--no-auto')
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                output = result.stdout
                # Parse the output to extract response and model info
                response = ""
                model_used = "mistral:latest"
                tools_used = []
                
                lines = output.split('\n')
                for line in lines:
                    if line.startswith('Answer:'):
                        response = line.replace('Answer:', '').strip()
                    elif 'Switching to' in line:
                        import re
                        match = re.search(r'Switching to ([^\s]+)', line)
                        if match:
                            model_used = match.group(1)
                    elif 'Model Switch]' in line:
                        import re
                        match = re.search(r'Selected ([^\s]+)', line)
                        if match:
                            model_used = match.group(1)
                
                # Check for tool usage
                if 'Based on web search' in response:
                    tools_used.append('web_search')
                if '=' in response and any(op in message for op in ['+', '-', '*', '/']):
                    tools_used.append('calculator')
                
                return {
                    "response": response or output.strip(),
                    "modelUsed": model_used,
                    "toolsUsed": tools_used
                }
            else:
                # Fallback to minimal chatbot
                cmd_fallback = [sys.executable, 'chatbot_minimal.py', '--query', message]
                result_fallback = subprocess.run(cmd_fallback, capture_output=True, text=True, timeout=30)
                
                if result_fallback.returncode == 0:
                    output = result_fallback.stdout
                    response = ""
                    lines = output.split('\n')
                    for line in lines:
                        if line.startswith('Answer:'):
                            response = line.replace('Answer:', '').strip()
                            break
                    
                    return {
                        "response": response or output.strip(),
                        "modelUsed": "mistral:latest",
                        "toolsUsed": []
                    }
                else:
                    raise Exception(f"Both chatbots failed: {result.stderr}")
                    
        except subprocess.TimeoutExpired:
            return {
                "response": "⏰ Request timed out. Please try again.",
                "modelUsed": "mistral:latest",
                "toolsUsed": []
            }
        except Exception as e:
            return {
                "response": f"❌ Error getting response: {str(e)}",
                "modelUsed": "mistral:latest",
                "toolsUsed": []
            }

def check_dependencies():
    """Check if required dependencies are available"""
    print("🔍 Checking dependencies...")
    
    # Check Python files
    required_files = ['chatbot_intelligent.py', 'chatbot_minimal.py']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ Missing file: {file}")
            return False
        print(f"✅ Found: {file}")
    
    # Try to import required Python packages
    try:
        import langchain_ollama
        print("✅ langchain_ollama available")
    except ImportError:
        print("❌ langchain_ollama not found. Install with: pip install langchain_ollama")
        return False
    
    return True

def main():
    print("🚀 Starting AI ChatBot Browser Server")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependencies missing. Please install them first.")
        return
    
    # Check if HTML file exists
    if not os.path.exists(HTML_FILE):
        print(f"❌ HTML file not found: {HTML_FILE}")
        return
    
    print(f"✅ Dependencies OK")
    print(f"📁 Serving: {HTML_FILE}")
    print(f"🌐 Server will start on: http://localhost:{PORT}")
    print(f"🤖 Chat API: http://localhost:{PORT}/chat")
    print(f"💚 Health check: http://localhost:{PORT}/health")
    print("\n" + "=" * 50)
    print("📝 Instructions:")
    print("1. Open your browser")
    print("2. Go to: http://localhost:8000")
    print("3. Start chatting!")
    print("\n💡 Make sure Ollama is running with required models")
    print("=" * 50)
    
    # Start server
    try:
        with socketserver.TCPServer(("", PORT), ChatBotHandler) as httpd:
            print(f"\n🎉 Server started successfully!")
            print(f"🌐 Open http://localhost:{PORT} in your browser")
            print("🛑 Press Ctrl+C to stop the server")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Server error: {e}")

if __name__ == "__main__":
    main()
