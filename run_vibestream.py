"""
VibeStream - Runner Script
"""
import os
import subprocess
import time
import signal
import sys

def run_server():
    """Run the Flask application"""
    # Remove existing database to start fresh
    if os.path.exists('vibestream.db'):
        os.remove('vibestream.db')
    
    print("Starting VibeStream application...")
    
    # Start the Flask application
    server_process = subprocess.Popen(
        ['python', 'vibestream_app.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        universal_newlines=True
    )
    
    # Handle graceful shutdown
    def signal_handler(sig, frame):
        print("Shutting down VibeStream application...")
        server_process.terminate()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        # Stream the output
        for line in server_process.stdout:
            print(line, end='')
    except KeyboardInterrupt:
        print("Shutting down VibeStream application...")
        server_process.terminate()
    
    server_process.wait()

if __name__ == "__main__":
    run_server()