"""
Simple script to check if the server is running
"""
import requests
import sys

def check_server():
    """Check if the server is running properly"""
    try:
        response = requests.get('http://localhost:5000/health')
        if response.status_code == 200:
            print("Server is running! Health check successful.")
            return True
        else:
            print(f"Error: Received status code {response.status_code}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    success = check_server()
    sys.exit(0 if success else 1)