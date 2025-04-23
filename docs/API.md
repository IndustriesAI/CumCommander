# VibeStream API Reference

This document provides details on the VibeStream API endpoints, request formats, and response structures.

## Base URL

All API endpoints are relative to the base URL:

```
https://vibestream.example.com/api
```

## Authentication

Most endpoints require authentication using a JWT token.

**Headers**:
```
Authorization: Bearer {jwt_token}
```

To obtain a token, use the authentication endpoints described below.

## Endpoints

### Authentication

#### Login

```
POST /auth/login
```

**Request Body**:
```json
{
  "email": "user@example.com",
  "password": "yourpassword"
}
```

**Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### Register

```
POST /auth/register
```

**Request Body**:
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "securepassword"
}
```

**Response**:
```json
{
  "message": "User registered successfully",
  "user_id": 123
}
```

#### Refresh Token

```
POST /auth/refresh
```

**Request Body**:
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

### Videos

#### List Videos

```
GET /videos
```

**Query Parameters**:
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 20, max: 100)
- `category_id`: Filter by category ID
- `search`: Search term in title or description
- `sort_by`: Sort field (options: newest, popular, trending)

**Response**:
```json
{
  "items": [
    {
      "id": 1,
      "title": "Introduction to VibeStream",
      "description": "Learn about VibeStream features",
      "thumbnail_url": "https://example.com/thumbnail1.jpg",
      "duration": 180,
      "views": 1250,
      "likes": 85,
      "category_id": 3,
      "created_at": "2025-01-15T14:30:00Z",
      "is_featured": true,
      "is_trending": false
    },
    {
      "id": 2,
      "title": "Content Monetization Strategies",
      "description": "How to monetize your videos",
      "thumbnail_url": "https://example.com/thumbnail2.jpg",
      "duration": 320,
      "views": 980,
      "likes": 67,
      "category_id": 2,
      "created_at": "2025-01-16T10:15:00Z",
      "is_featured": true,
      "is_trending": true
    }
  ],
  "total": 145,
  "page": 1,
  "per_page": 20,
  "total_pages": 8
}
```

#### Get Video Details

```
GET /videos/{video_id}
```

**Response**:
```json
{
  "id": 1,
  "title": "Introduction to VibeStream",
  "description": "Learn about VibeStream features and how to use the platform effectively for video content management and discovery.",
  "thumbnail_url": "https://example.com/thumbnail1.jpg",
  "source_url": "https://example.com/video1.mp4",
  "streamtape_url": "https://streamtape.com/v/abcdef123456",
  "streamtape_id": "abcdef123456",
  "embed_code": "<iframe src='https://streamtape.com/e/abcdef123456' width='100%' height='100%' allowfullscreen></iframe>",
  "duration": 180,
  "views": 1250,
  "likes": 85,
  "category_id": 3,
  "category_name": "Tutorials",
  "created_at": "2025-01-15T14:30:00Z",
  "updated_at": "2025-01-20T09:45:00Z",
  "is_featured": true,
  "is_trending": false,
  "seo_title": "VibeStream Introduction - Learn Platform Features",
  "seo_description": "Comprehensive guide to VibeStream features and capabilities for content creators and marketers.",
  "tags": ["tutorial", "introduction", "guide", "features"]
}
```

#### Like a Video

```
POST /videos/{video_id}/like
```

**Response**:
```json
{
  "id": 1,
  "likes": 86
}
```

#### Get Related Videos

```
GET /videos/{video_id}/related
```

**Query Parameters**:
- `limit`: Number of related videos to return (default: 6, max: 20)

**Response**:
```json
[
  {
    "id": 5,
    "title": "Advanced VibeStream Features",
    "thumbnail_url": "https://example.com/thumbnail5.jpg",
    "duration": 245,
    "views": 782,
    "likes": 43
  },
  {
    "id": 8,
    "title": "VibeStream for Businesses",
    "thumbnail_url": "https://example.com/thumbnail8.jpg",
    "duration": 310,
    "views": 592,
    "likes": 37
  }
]
```

### Categories

#### List Categories

```
GET /categories
```

**Response**:
```json
[
  {
    "id": 1,
    "name": "Entertainment",
    "slug": "entertainment",
    "description": "Entertainment videos",
    "is_active": true
  },
  {
    "id": 2,
    "name": "Education",
    "slug": "education",
    "description": "Educational content",
    "is_active": true
  },
  {
    "id": 3,
    "name": "Tutorials",
    "slug": "tutorials",
    "description": "How-to guides and tutorials",
    "is_active": true
  }
]
```

#### Get Category Details

```
GET /categories/{category_id}
```

**Response**:
```json
{
  "id": 3,
  "name": "Tutorials",
  "slug": "tutorials",
  "description": "How-to guides and tutorials",
  "is_active": true,
  "video_count": 35
}
```

#### Get Category By Slug

```
GET /categories/slug/{slug}
```

**Response**:
```json
{
  "id": 3,
  "name": "Tutorials",
  "slug": "tutorials",
  "description": "How-to guides and tutorials",
  "is_active": true,
  "video_count": 35
}
```

### Featured Content

#### Get Trending Videos

```
GET /trending
```

**Query Parameters**:
- `limit`: Number of trending videos to return (default: 8, max: 50)

**Response**:
```json
[
  {
    "id": 12,
    "title": "Video Monetization Strategies",
    "thumbnail_url": "https://example.com/thumbnail12.jpg",
    "views": 2580,
    "likes": 198,
    "category_id": 2,
    "created_at": "2025-01-18T12:30:00Z"
  },
  {
    "id": 15,
    "title": "Social Media Integration",
    "thumbnail_url": "https://example.com/thumbnail15.jpg",
    "views": 1890,
    "likes": 143,
    "category_id": 3,
    "created_at": "2025-01-19T10:45:00Z"
  }
]
```

#### Get Newest Videos

```
GET /newest
```

**Query Parameters**:
- `limit`: Number of newest videos to return (default: 8, max: 50)

**Response**:
```json
[
  {
    "id": 25,
    "title": "Email Marketing Campaigns",
    "thumbnail_url": "https://example.com/thumbnail25.jpg",
    "views": 520,
    "likes": 48,
    "category_id": 4,
    "created_at": "2025-01-22T15:20:00Z"
  },
  {
    "id": 24,
    "title": "Analytics Dashboard Tutorial",
    "thumbnail_url": "https://example.com/thumbnail24.jpg",
    "views": 480,
    "likes": 36,
    "category_id": 3,
    "created_at": "2025-01-22T11:10:00Z"
  }
]
```

#### Get Featured Videos

```
GET /featured
```

**Query Parameters**:
- `limit`: Number of featured videos to return (default: 5, max: 20)

**Response**:
```json
[
  {
    "id": 1,
    "title": "Introduction to VibeStream",
    "thumbnail_url": "https://example.com/thumbnail1.jpg",
    "views": 1250,
    "likes": 85,
    "category_id": 3,
    "created_at": "2025-01-15T14:30:00Z"
  },
  {
    "id": 2,
    "title": "Content Monetization Strategies",
    "thumbnail_url": "https://example.com/thumbnail2.jpg",
    "views": 980,
    "likes": 67,
    "category_id": 2,
    "created_at": "2025-01-16T10:15:00Z"
  }
]
```

### Search

```
GET /search
```

**Query Parameters**:
- `q`: Search query
- `page`: Page number (default: 1)
- `per_page`: Items per page (default: 12, max: 50)
- `category_id`: Filter by category
- `sort_by`: Sort field (options: relevance, newest, popular)

**Response**:
```json
{
  "items": [
    {
      "id": 12,
      "title": "Video Monetization Strategies",
      "description": "Learn how to effectively monetize your video content",
      "thumbnail_url": "https://example.com/thumbnail12.jpg",
      "duration": 420,
      "views": 2580,
      "likes": 198,
      "category_id": 2,
      "created_at": "2025-01-18T12:30:00Z"
    },
    {
      "id": 18,
      "title": "Advanced Monetization Techniques",
      "description": "Take your monetization to the next level",
      "thumbnail_url": "https://example.com/thumbnail18.jpg",
      "duration": 380,
      "views": 1420,
      "likes": 112,
      "category_id": 2,
      "created_at": "2025-01-20T09:15:00Z"
    }
  ],
  "total": 12,
  "page": 1,
  "per_page": 12,
  "total_pages": 1
}
```

## Error Responses

All API errors return a JSON object with an error message:

```json
{
  "error": "Error message description"
}
```

### Common HTTP Status Codes

- `200 OK`: Request succeeded
- `201 Created`: Resource created successfully
- `400 Bad Request`: Invalid request parameters
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Authenticated but not authorized
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Request validation error
- `500 Internal Server Error`: Server error

## Rate Limiting

API requests are rate limited to 100 requests per minute per user. When exceeded, requests will return a `429 Too Many Requests` status code.

**Response Headers**:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1612345678
```

## Pagination

List endpoints support pagination with the following query parameters:

- `page`: Page number (starting from 1)
- `per_page`: Items per page

Paginated responses include metadata:

```json
{
  "items": [...],
  "total": 145,
  "page": 1,
  "per_page": 20,
  "total_pages": 8
}
```