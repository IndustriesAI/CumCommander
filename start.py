"""
VibeStream - Start Script
"""
import os
import subprocess
import sys

# Change this to match your FastAPI app
app_module = "main:app"
host = "0.0.0.0"
port = 5000

# Start the application
if __name__ == "__main__":
    try:
        # Use uvicorn to run the FastAPI app
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            app_module, 
            "--host", host, 
            "--port", str(port)
        ], check=True)
    except KeyboardInterrupt:
        print("Server stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"Error starting server: {str(e)}")
        sys.exit(1)