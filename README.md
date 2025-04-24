# VibeStream - Video Content Platform

VibeStream is a comprehensive video content aggregation and monetization platform leveraging advanced technologies to enhance user discovery, engagement, and content performance.

## Running the EPorner API Test Application

Due to Replit's timeout constraints with the full application, we've created several lightweight test applications specifically for testing the EPorner API integration:

### Option 1: Using Direct Server

The simplest way to run the EPorner API test application is using the direct server script:

```bash
python direct_server.py
```

This will start a minimal Flask application with EPorner API routes at http://0.0.0.0:5000

### Option 2: Using Gunicorn Directly

You can also run the minimal application directly with Gunicorn:

```bash
gunicorn --bind 0.0.0.0:5000 --reuse-port minimal_app:app
```

### Option 3: Ultra-Lightweight Test App

For an even more minimal application, you can use:

```bash
gunicorn --bind 0.0.0.0:5000 --reuse-port eporner_test_app:app
```

## Testing the API

Once the server is running, you can test the API using one of these methods:

1. **Web Interface**: Visit http://0.0.0.0:5000 in your browser to use the web interface (if using minimal_app.py).

2. **API Endpoints**: Make direct requests to the API endpoints:
   - Search: `/api/eporner/search?q=nature&page=1&per_page=5`
   - Trending: `/api/eporner/trending?page=1&per_page=5`
   - Categories: `/api/eporner/categories`
   - Videos by Category: `/api/eporner/categories/<category>?page=1&per_page=5`
   - Video Details: `/api/eporner/video/<video_id>`

3. **Test Script**: Run the test script to test all API endpoints:
   ```bash
   python test_eporner_api.py
   ```

4. **Example Script**: Run the example script to see how to use the API programmatically:
   ```bash
   python examples/eporner_integration_example.py
   ```

## Documentation

Detailed documentation about the EPorner API integration is available in:

```
docs/EPORNER_INTEGRATION.md
```

## API Keys

To test the video import functionality, you need to set the following environment variables:

- `STREAMTAPE_LOGIN`: Your StreamTape login
- `STREAMTAPE_KEY`: Your StreamTape API key
- `DOODSTREAM_API_KEY`: Your DoodStream API key

## Full Application

The full VibeStream application includes many more features beyond the EPorner API integration, including:

- Social media auto-posting
- Email marketing with drip campaigns
- Content monetization
- User management
- Video processing
- Analytics
- and more...

Due to Replit's timeout constraints, the full application cannot be easily started in this environment. The lightweight test applications are provided to demonstrate and test specific functionality.