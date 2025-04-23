# VibeStream Replit Guide

This guide provides instructions specifically for running VibeStream in the Replit environment.

## Running the Application

### Option 1: Using the Replit Run Button

The simplest way to run the application is to:

1. Click the "Run" button at the top of the Replit UI
2. Replit will execute the command configured in the `.replit` file
3. Wait for the application to start (this may take a few moments)
4. Once started, you can access the application using the Webview tab

### Option 2: Manual Execution

If you prefer to run the application manually:

1. Open the Shell tab in Replit
2. Run one of the following commands:
   - For the simple demo version: `python simple_app.py`
   - For the full application: `python start.py`
3. The application will start and be accessible via the URL shown in the console

## Development Workflow

When developing in Replit:

1. Make changes to the code
2. Stop any running application (using Ctrl+C in the Shell)
3. Run the application again to see your changes
4. Use the Webview tab to interact with the application

## Troubleshooting

### Application Won't Start

If the application fails to start:

1. Check the error messages in the Shell
2. Ensure all dependencies are installed (they should be automatically installed by Replit)
3. Verify the database connection is working
4. Try running the simpler version with `python simple_app.py`

### Database Connection Issues

If you encounter database connection problems:

1. Make sure the DATABASE_URL environment variable is correctly set
2. Check that PostgreSQL is running (should be available in Replit)
3. Try running `python check_db.py` to verify the database connection

## Demo Mode

For demonstration purposes, you can use the `simple_app.py` which:

1. Uses in-memory data instead of a database
2. Provides sample videos to showcase the UI
3. Implements all core routes and templates
4. Doesn't require external service connections

Run it with:

```
python simple_app.py
```

## Environment Variables

In Replit, you can set environment variables using the Secrets tab:

1. Click on the lock icon in the left sidebar
2. Add your secrets (API keys, database credentials, etc.)
3. Restart your application to apply the changes

Required variables:
- `DATABASE_URL`: PostgreSQL connection string
- `SECRET_KEY`: Secret key for Flask sessions
- `STREAMTAPE_LOGIN` and `STREAMTAPE_KEY`: For video hosting
- `SENDGRID_API_KEY`: For email marketing
- `OPENAI_API_KEY`: For AI features

## Getting Help

If you encounter issues with the application in Replit:

1. Check the documentation
2. Review the error logs in the Shell
3. Try simplifying your setup (using `simple_app.py`)
4. Reach out to the support team