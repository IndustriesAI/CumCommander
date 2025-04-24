"""
Direct Python HTTP server for ultra-fast startup
This module provides a simple HTTP server with no framework dependencies
"""

import os
import sys
import socket
import logging
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Setup logging with minimal config
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("direct_server")
logger.info("Starting direct HTTP server")

# Track startup time
start_time = time.time()

class SimpleHandler(BaseHTTPRequestHandler):
    """Ultra-simple HTTP request handler"""
    
    def _set_headers(self, status_code=200, content_type='text/html'):
        self.send_response(status_code)
        self.send_header('Content-type', content_type)
        self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        url = urlparse(self.path)
        path = url.path
        
        # Health check endpoint (critical for startup detection)
        if path == '/health':
            self._set_headers(200, 'application/json')
            response = f'{{"status":"ok","startup_time_ms":{int((time.time() - start_time) * 1000)}}}'
            self.wfile.write(response.encode('utf-8'))
            return
        
        # Home page
        if path == '/':
            self._set_headers()
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>VibeStream Platform</title>
                <style>
                    body {{ font-family: sans-serif; margin: 20px; line-height: 1.6; }}
                    h1 {{ color: #333; }}
                    .card {{ background: #f4f4f4; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                    .info {{ color: #0066cc; }}
                </style>
            </head>
            <body>
                <h1>VibeStream Platform</h1>
                <div class="card">
                    <p>Running in direct HTTP server mode for optimal startup performance.</p>
                    <p class="info">Startup time: {time.time() - start_time:.3f} seconds</p>
                </div>
                <div class="card">
                    <h3>Available Endpoints:</h3>
                    <ul>
                        <li><a href="/health">/health</a> - Health check endpoint</li>
                        <li><a href="/api/version">/api/version</a> - API version information</li>
                    </ul>
                </div>
            </body>
            </html>
            """
            self.wfile.write(html.encode('utf-8'))
            return
        
        # API version endpoint
        if path == '/api/version':
            self._set_headers(200, 'application/json')
            response = f'''{{
                "name": "VibeStream",
                "version": "0.8.0",
                "mode": "direct-http-server",
                "startup_time_ms": {int((time.time() - start_time) * 1000)}
            }}'''
            self.wfile.write(response.encode('utf-8'))
            return
        
        # Other endpoints - return 404
        self._set_headers(404, 'text/plain')
        self.wfile.write(b'Not Found')

def run_server(port=5000, server_class=HTTPServer, handler_class=SimpleHandler):
    """Run the HTTP server"""
    server_address = ('0.0.0.0', port)
    httpd = server_class(server_address, handler_class)
    logger.info(f"Starting server on port {port}")
    httpd.serve_forever()

if __name__ == "__main__":
    # Get port from environment or use default
    port = int(os.environ.get('PORT', 5000))
    
    # Start the server in a separate thread
    server_thread = threading.Thread(target=run_server, args=(port,))
    server_thread.daemon = True
    server_thread.start()
    
    startup_time = time.time() - start_time
    logger.info(f"Server started in {startup_time:.3f} seconds")
    
    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Server shutting down")
        sys.exit(0)