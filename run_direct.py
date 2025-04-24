"""
Run direct HTTP server without any framework dependencies
"""
import sys
import logging
import time

# Set up basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("direct_runner")
logger.info("VibeStream direct runner starting")

# Record startup time
start_time = time.time()

try:
    # Import and run the direct server
    from direct_server import run_server
    logger.info("Successfully imported direct_server")
    
    # Run the server (this will block)
    run_server(port=5000)
    
except ImportError as e:
    logger.error(f"Failed to import direct_server: {e}")
    
    # Create an emergency HTTP server if direct_server fails
    try:
        from http.server import HTTPServer, BaseHTTPRequestHandler
        
        class EmergencyHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                
                html = """
                <html>
                <head><title>VibeStream Emergency Mode</title></head>
                <body>
                    <h1>VibeStream Emergency Mode</h1>
                    <p>The application is running in emergency mode.</p>
                </body>
                </html>
                """
                self.wfile.write(html.encode('utf-8'))
        
        logger.info("Starting emergency HTTP server")
        server = HTTPServer(('0.0.0.0', 5000), EmergencyHandler)
        server.serve_forever()
        
    except Exception as e:
        logger.critical(f"Failed to start emergency server: {e}")
        sys.exit(1)