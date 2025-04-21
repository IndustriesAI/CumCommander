#!/usr/bin/env python3
"""
VibeStream - Setup and Run Script
This script initializes the database and starts the application
"""
import os
import sys
import subprocess
from app import app

def check_database():
    """Check if the database is configured and accessible"""
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        print("Error: DATABASE_URL environment variable is not set.")
        print("Make sure your database is configured correctly.")
        return False
    
    try:
        with app.app_context():
            # Import here to avoid circular imports
            from models import db
            # Try to execute a simple query
            db.session.execute("SELECT 1")
        print("Database connection successful!")
        return True
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return False

def initialize_database():
    """Initialize the database with sample data"""
    print("\n--- Initializing database ---")
    
    # Run database initialization scripts
    try:
        print("Creating tables and basic data...")
        import init_db
        print("Adding sample videos...")
        import add_sample_videos
        print("Database initialization complete!\n")
        return True
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False

def run_frontend():
    """Start the Next.js frontend development server"""
    print("\n--- Starting frontend development server ---")
    
    try:
        # Use subprocess to start the frontend server
        process = subprocess.Popen(
            ["npm", "run", "dev"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Print some initial lines from the frontend server
        for _ in range(10):  # Print first 10 lines
            line = process.stdout.readline()
            if not line:
                break
            print(line.strip())
        
        print("Frontend server started successfully!")
        print("Access the frontend at: http://localhost:3000")
        print("Press Ctrl+C to stop all servers when done.\n")
        
        return process
    except Exception as e:
        print(f"Error starting frontend: {e}")
        return None

def main():
    """Main function to set up and run the application"""
    print("\n=== VibeStream Setup and Run ===\n")
    
    # Check database connection
    if not check_database():
        print("Database check failed. Please configure your database and try again.")
        sys.exit(1)
    
    # Initialize database
    if not initialize_database():
        print("Database initialization failed. Please check the errors and try again.")
        sys.exit(1)
    
    # Start frontend (done separately by Replit workflow)
    # frontend_process = run_frontend()
    
    print("\n--- Setup complete ---")
    print("The VibeStream application is now running!")
    print("Backend API is available at: http://localhost:5000/api")
    print("Frontend is served by the Replit workflow")
    
    try:
        # Keep the script running
        print("\nPress Ctrl+C to stop the server...")
        while True:
            pass
    except KeyboardInterrupt:
        print("\nShutting down server...")
        # if frontend_process:
        #     frontend_process.terminate()
        print("Server stopped.")

if __name__ == "__main__":
    main()