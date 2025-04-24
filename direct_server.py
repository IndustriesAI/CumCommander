"""
VibeStream - Direct Server Runner
This script allows running the minimal application directly without going through Replit's workflow system.
"""
import os
import sys
import subprocess
import time
import threading

def run_server():
    """Run the minimal Flask application directly"""
    # Use gunicorn for production-like server
    server_process = subprocess.Popen(
        ["gunicorn", "--bind", "0.0.0.0:5000", "--reuse-port", "minimal_app:app"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )
    
    # Start a thread to continuously read and print the server output
    def monitor_output():
        for line in server_process.stdout:
            print(f"[SERVER] {line.strip()}")
    
    output_thread = threading.Thread(target=monitor_output)
    output_thread.daemon = True
    output_thread.start()
    
    print("\n" + "=" * 80)
    print("Direct server is running!")
    print(f"Access the EPorner API test application at: http://0.0.0.0:5000")
    print("=" * 80 + "\n")
    
    try:
        # Keep the script running until interrupted
        while True:
            time.sleep(1)
            # Check if the server is still running
            if server_process.poll() is not None:
                print("\n[ERROR] Server process terminated unexpectedly.")
                print(f"Exit code: {server_process.returncode}")
                break
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        # Terminate the server process
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print("Server didn't terminate gracefully, forcing...")
            server_process.kill()

if __name__ == "__main__":
    run_server()