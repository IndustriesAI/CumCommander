"""
VibeStream - Server Starter
"""
import sys
import uvicorn
print("Starting FastAPI server...")
if __name__ == "__main__":
    try:
        uvicorn.run("main:app", host="0.0.0.0", port=5000)
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)