"""
Simple script to run the VibeStream application
"""
from main import app

if __name__ == "__main__":
    # Start the server
    app.run(host="0.0.0.0", port=5000, debug=True)