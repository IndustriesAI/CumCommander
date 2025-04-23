"""
Replit-specific startup script for the VibeStream application.
This file is used by Replit to start the application when the 'Start application' button is clicked.
It's a simplified version for better compatibility with Replit's environment.
"""
import sys
import subprocess
import time
import os

PORT = 5000
HOST = "0.0.0.0"

def main():
    """Start the application using Flask's development server"""
    print(f"Starting VibeStream on {HOST}:{PORT}...")
    
    # Use the simple app for demonstration
    command = [sys.executable, "simple_app.py"]
    
    # Run the command and wait for it to complete
    process = subprocess.Popen(command)
    
    # Keep the script running to prevent Replit from restarting
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        process.terminate()
        process.wait()

if __name__ == "__main__":
    main()