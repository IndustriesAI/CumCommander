"""
VibeStream - Server Runner
This file is used to run the FastAPI application with Uvicorn
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)