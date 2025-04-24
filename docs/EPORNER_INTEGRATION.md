# EPorner API Integration Documentation

This document provides details on the integration of EPorner API v2 into the VibeStream platform.

## Overview

The EPorner API integration allows VibeStream to search, browse, and import videos from EPorner.com, expanding the content sources available to the platform. The integration uses the EPorner API v2, which provides access to a wide range of video content, categories, and metadata.

## Components

The integration consists of the following components:

1. **EPorner Collector (`crux/collectors/eporner_collector.py`)**
   - Handles direct communication with the EPorner API
   - Provides methods for searching videos, getting video details, browsing categories, etc.
   - Normalizes data to fit the VibeStream platform's structure

2. **EPorner API Routes (`api_routes_eporner.py`)**
   - Exposes the EPorner functionality through REST API endpoints
   - Handles authentication, parameter validation, and error handling
   - Integrates with StreamTape and DoodStream for video importing

3. **CruxManager Integration (`crux/crux_manager.py`)**
   - Updates to the central manager to include EPorner as a content source
   - Provides consistent interfaces for searching, retrieving, and importing content
   - Ensures compatibility with existing content workflow

4. **Example and Test Scripts**
   - `examples/eporner_integration_example.py` - Shows how to use the integration programmatically
   - `test_eporner_api.py` - Tests the API endpoints for functionality
   - `eporner_test_app.py` - Lightweight application specifically for testing the EPorner integration

## API Endpoints

The following API endpoints are available for EPorner integration:

1. **Search Videos**
   - Endpoint: `/api/eporner/search`
   - Method: GET
   - Parameters:
     - `q`: Search query (required)
     - `page`: Page number (default: 1)
     - `per_page`: Results per page (default: 20)
     - `order`: Sort order (default: top-weekly)
   - Description: Searches for videos on EPorner based on the provided query

2. **Trending Videos**
   - Endpoint: `/api/eporner/trending`
   - Method: GET
   - Parameters:
     - `page`: Page number (default: 1)
     - `per_page`: Results per page (default: 20)
     - `order`: Sort order (default: top-weekly)
   - Description: Gets trending videos from EPorner

3. **Categories**
   - Endpoint: `/api/eporner/categories`
   - Method: GET
   - Description: Gets a list of available categories from EPorner

4. **Videos by Category**
   - Endpoint: `/api/eporner/categories/<category>`
   - Method: GET
   - Parameters:
     - `page`: Page number (default: 1)
     - `per_page`: Results per page (default: 20)
     - `order`: Sort order (default: latest)
   - Description: Gets videos from a specific category

5. **Video Details**
   - Endpoint: `/api/eporner/video/<video_id>`
   - Method: GET
   - Description: Gets detailed information about a specific video

6. **Import Video**
   - Endpoint: `/api/eporner/import`
   - Method: POST
   - Parameters (JSON body):
     - `video_id`: EPorner video ID (required)
     - `providers`: List of hosting providers (default: ["streamtape", "doodstream"])
   - Description: Imports a video from EPorner to the specified hosting providers
   - Note: Requires admin access and API credentials for the hosting providers

## Usage Examples

### Searching for Videos

```
GET /api/eporner/search?q=nature&page=1&per_page=10&order=latest
```

Response:
```json
{
  "success": true,
  "videos": [
    {
      "id": "abc123",
      "title": "Example Video",
      "length": "12:34",
      "length_sec": 754,
      "thumbnail": "https://example.com/thumb.jpg",
      ...
    },
    ...
  ],
  "page": 1,
  "total_pages": 10,
  "total_videos": 100
}
```

### Getting Categories

```
GET /api/eporner/categories
```

Response:
```json
{
  "success": true,
  "categories": [
    {
      "id": "category1",
      "name": "Category Name 1",
      "videos": 123
    },
    ...
  ]
}
```

### Importing a Video

```
POST /api/eporner/import
Content-Type: application/json

{
  "video_id": "abc123",
  "providers": ["streamtape", "doodstream"]
}
```

Response:
```json
{
  "success": true,
  "video": {
    "id": "abc123",
    "title": "Example Video",
    ...
  },
  "uploads": {
    "streamtape": {
      "success": true,
      "url": "https://streamtape.com/e/xyz123",
      ...
    },
    "doodstream": {
      "success": true,
      "url": "https://doodstream.com/d/xyz123",
      ...
    }
  }
}
```

## Implementation Details

### Data Flow

1. User makes a request to an EPorner API endpoint
2. The API routes validate the request and parameters
3. The routes call the appropriate method on the EPorner collector
4. The collector makes requests to the EPorner API v2
5. The collector normalizes the response data
6. The API routes return the normalized data to the user

For import operations:
1. User requests to import a video with a specific ID
2. The API routes validate the request and check authorization
3. The routes fetch the video details from EPorner
4. The video is uploaded to the specified hosting providers
5. The upload results are returned to the user

### Authentication

The EPorner API v2 does not require authentication for accessing public content. However, importing videos requires authentication with the hosting providers (StreamTape and DoodStream). The API credentials for these providers should be set as environment variables:

- `STREAMTAPE_LOGIN` - StreamTape login
- `STREAMTAPE_KEY` - StreamTape API key
- `DOODSTREAM_API_KEY` - DoodStream API key

### Rate Limiting

To be respectful to the EPorner API, rate limiting is implemented with a default delay of 1 second between requests. This can be adjusted in the `eporner_collector.py` file by modifying the `rate_limit_delay` parameter.

## Testing

The integration can be tested using the provided test scripts and applications:

1. **Command Line Examples**:
   - Run `python examples/eporner_integration_example.py` to test programmatic usage
   - Run `python test_eporner_api.py` to test the API endpoints

2. **Test Application**:
   - Run `./run_eporner_test.sh` to start the lightweight test application
   - Access the application at `http://localhost:5000`
   - Use the provided links to test the different endpoints

## Limitations and Future Improvements

1. **Content Filtering**: The current implementation does not include comprehensive content filtering. It relies on EPorner's own filtering capabilities.

2. **Error Handling**: While basic error handling is implemented, more comprehensive error handling could be added for production use.

3. **User Authentication**: The API routes currently use a basic admin check for import operations. A more comprehensive authentication system could be implemented.

4. **Performance Optimization**: The current implementation focuses on functionality rather than performance. Performance optimizations could be made for production use.

5. **Video Downloading**: The current implementation does not include direct video downloading from EPorner. This could be added in the future if needed.

6. **Caching**: Adding a caching layer could improve performance and reduce the number of requests to the EPorner API.

## Conclusion

The EPorner API integration provides a valuable addition to the VibeStream platform, expanding the available content sources. The integration is designed to be modular and consistent with the existing platform architecture, making it easy to maintain and extend.