# VibeStream Database Schema

This document outlines the database schema for the VibeStream application, including tables, relationships, and field descriptions.

## Entity Relationship Diagram

```
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│     Users     │       │    Videos     │       │  Categories   │
├───────────────┤       ├───────────────┤       ├───────────────┤
│ id            │       │ id            │       │ id            │
│ username      │       │ title         │       │ name          │
│ email         │       │ description   │       │ slug          │
│ password_hash │       │ thumbnail_url │       │ description   │
│ is_admin      │       │ url           │       │ is_active     │
│ is_active     │       │ duration      │       └───────────────┘
│ created_at    │       │ views         │              ▲
└───────────────┘       │ likes         │              │
        │               │ category_id   │──────────────┘
        │               │ created_at    │
        │               │ updated_at    │
        │               │ is_featured   │
        │               │ is_trending   │
        │               └───────────────┘
        │                      ▲
        │                      │
┌───────────────┐       ┌───────────────┐
│   Comments    │       │ SocialPosts   │
├───────────────┤       ├───────────────┤
│ id            │       │ id            │
│ user_id       │───────│ video_id      │
│ video_id      │       │ platform      │
│ content       │       │ post_id       │
│ created_at    │       │ post_url      │
└───────────────┘       │ created_at    │
                        └───────────────┘

┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│   Settings    │       │ EmailTemplates│       │ Subscribers   │
├───────────────┤       ├───────────────┤       ├───────────────┤
│ id            │       │ id            │       │ id            │
│ key           │       │ name          │       │ email         │
│ value         │       │ subject       │       │ name          │
│ description   │       │ content_html  │       │ subscribed_at │
└───────────────┘       │ content_text  │       │ is_active     │
                        └───────────────┘       └───────────────┘
                                                        ▲
                                                        │
┌───────────────┐       ┌───────────────┐       ┌───────────────┐
│ EmailCampaigns│       │ CampaignStats │       │ Unsubscribes  │
├───────────────┤       ├───────────────┤       ├───────────────┤
│ id            │       │ id            │       │ id            │
│ name          │       │ campaign_id   │───────│ subscriber_id │
│ template_id   │       │ delivered     │       │ reason        │
│ status        │       │ opened        │       │ created_at    │
│ scheduled_at  │       │ clicked       │       └───────────────┘
│ sent_at       │       │ created_at    │
└───────────────┘       └───────────────┘

┌───────────────┐       ┌───────────────┐
│MonetizationLinks      │ AnalyticsEvents│
├───────────────┤       ├───────────────┤
│ id            │       │ id            │
│ video_id      │       │ event_type    │
│ affiliate_id  │       │ user_id       │
│ platform      │       │ video_id      │
│ url           │       │ event_metadata│
│ created_at    │       │ ip_address    │
└───────────────┘       │ user_agent    │
                        │ created_at    │
                        └───────────────┘
```

## Tables

### Users

Stores user account information.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| username      | VARCHAR(64)   | Unique username                           |
| email         | VARCHAR(255)  | Unique email address                      |
| password_hash | VARCHAR(256)  | Hashed password                           |
| is_admin      | BOOLEAN       | Admin status flag                         |
| is_active     | BOOLEAN       | Account active status                     |
| created_at    | TIMESTAMP     | Account creation timestamp                |
| updated_at    | TIMESTAMP     | Last update timestamp                     |

### Categories

Organizes videos into categories.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| name          | VARCHAR(64)   | Category name                             |
| slug          | VARCHAR(64)   | URL-friendly identifier                   |
| description   | TEXT          | Category description                      |
| is_active     | BOOLEAN       | Active status flag                        |

### Videos

Stores video content metadata.

| Column         | Type          | Description                               |
|----------------|---------------|-------------------------------------------|
| id             | SERIAL        | Primary key                               |
| title          | VARCHAR(255)  | Video title                               |
| description    | TEXT          | Video description                         |
| url            | VARCHAR(1024) | Video URL                                 |
| thumbnail_url  | VARCHAR(1024) | Thumbnail image URL                       |
| duration       | INTEGER       | Video duration in seconds                 |
| views          | INTEGER       | View count                                |
| likes          | INTEGER       | Like count                                |
| category_id    | INTEGER       | Foreign key to Categories                 |
| source_id      | VARCHAR(128)  | Original source ID                        |
| source_platform| VARCHAR(64)   | Original platform (YouTube, etc.)         |
| source_url     | VARCHAR(1024) | Original source URL                       |
| streamtape_url | VARCHAR(1024) | StreamTape URL                            |
| streamtape_id  | VARCHAR(128)  | StreamTape ID                             |
| embed_code     | TEXT          | Embed code for the video                  |
| created_at     | TIMESTAMP     | Creation timestamp                        |
| updated_at     | TIMESTAMP     | Last update timestamp                     |
| is_featured    | BOOLEAN       | Featured video flag                       |
| is_trending    | BOOLEAN       | Trending video flag                       |
| seo_title      | VARCHAR(255)  | SEO-optimized title                       |
| seo_description| TEXT          | SEO-optimized description                 |

### Comments

User comments on videos.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| user_id       | INTEGER       | Foreign key to Users                      |
| video_id      | INTEGER       | Foreign key to Videos                     |
| content       | TEXT          | Comment content                           |
| created_at    | TIMESTAMP     | Creation timestamp                        |

### SocialPosts

Tracks social media posts made about videos.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| video_id      | INTEGER       | Foreign key to Videos                     |
| platform      | VARCHAR(64)   | Social media platform                     |
| post_id       | VARCHAR(128)  | Platform-specific post ID                 |
| post_url      | VARCHAR(1024) | URL to the social media post              |
| created_at    | TIMESTAMP     | Post creation timestamp                   |
| status        | VARCHAR(32)   | Post status (published, failed, etc.)     |

### Settings

Application configuration settings.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| key           | VARCHAR(64)   | Setting key                               |
| value         | TEXT          | Setting value                             |
| description   | TEXT          | Setting description                       |

### EmailTemplates

Templates for email campaigns.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| name          | VARCHAR(128)  | Template name                             |
| subject       | VARCHAR(255)  | Email subject line                        |
| content_html  | TEXT          | HTML content                              |
| content_text  | TEXT          | Plain text fallback                       |
| created_at    | TIMESTAMP     | Creation timestamp                        |
| updated_at    | TIMESTAMP     | Last update timestamp                     |

### EmailCampaigns

Email marketing campaigns.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| name          | VARCHAR(128)  | Campaign name                             |
| template_id   | INTEGER       | Foreign key to EmailTemplates             |
| status        | VARCHAR(32)   | Campaign status                           |
| scheduled_at  | TIMESTAMP     | Scheduled send time                       |
| sent_at       | TIMESTAMP     | Actual send time                          |
| created_at    | TIMESTAMP     | Creation timestamp                        |

### Subscribers

Email subscribers list.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| email         | VARCHAR(255)  | Subscriber email                          |
| name          | VARCHAR(128)  | Subscriber name                           |
| subscribed_at | TIMESTAMP     | Subscription timestamp                    |
| is_active     | BOOLEAN       | Active subscription status                |

### CampaignStats

Email campaign performance statistics.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| campaign_id   | INTEGER       | Foreign key to EmailCampaigns             |
| delivered     | INTEGER       | Count of delivered emails                 |
| opened        | INTEGER       | Count of opened emails                    |
| clicked       | INTEGER       | Count of clicked emails                   |
| created_at    | TIMESTAMP     | Record creation timestamp                 |

### Unsubscribes

Tracks email unsubscribe events.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| subscriber_id | INTEGER       | Foreign key to Subscribers                |
| reason        | TEXT          | Unsubscribe reason (optional)             |
| created_at    | TIMESTAMP     | Unsubscribe timestamp                     |

### MonetizationLinks

Affiliate and monetization links for videos.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| video_id      | INTEGER       | Foreign key to Videos                     |
| affiliate_id  | VARCHAR(128)  | Affiliate ID                              |
| platform      | VARCHAR(64)   | Monetization platform                     |
| url           | VARCHAR(1024) | Monetized link URL                        |
| created_at    | TIMESTAMP     | Creation timestamp                        |

### AnalyticsEvents

Tracks user interaction events for analytics.

| Column        | Type          | Description                               |
|---------------|---------------|-------------------------------------------|
| id            | SERIAL        | Primary key                               |
| event_type    | VARCHAR(64)   | Event type identifier                     |
| user_id       | INTEGER       | Foreign key to Users (nullable)           |
| video_id      | INTEGER       | Foreign key to Videos (nullable)          |
| event_metadata| JSONB         | Additional event data                     |
| ip_address    | VARCHAR(45)   | User IP address                           |
| user_agent    | TEXT          | User agent string                         |
| created_at    | TIMESTAMP     | Event timestamp                           |

## Indexes

### Primary Keys
- All tables have a primary key on the `id` column

### Foreign Keys
- `Videos.category_id` → `Categories.id`
- `Comments.user_id` → `Users.id`
- `Comments.video_id` → `Videos.id`
- `SocialPosts.video_id` → `Videos.id`
- `EmailCampaigns.template_id` → `EmailTemplates.id`
- `CampaignStats.campaign_id` → `EmailCampaigns.id`
- `Unsubscribes.subscriber_id` → `Subscribers.id`
- `MonetizationLinks.video_id` → `Videos.id`

### Additional Indexes
- `Users.username` (unique)
- `Users.email` (unique)
- `Categories.slug` (unique)
- `Videos.created_at`
- `Videos.views`
- `Videos.likes`
- `Videos.is_featured`
- `Videos.is_trending`
- `Subscribers.email` (unique)
- `AnalyticsEvents.created_at`
- `AnalyticsEvents.event_type`

## Constraints

- Videos must belong to an existing category
- Comments must be linked to existing users and videos
- Social posts must be linked to existing videos
- Email campaigns must use existing templates
- Campaign stats must be linked to existing campaigns
- Unsubscribes must reference existing subscribers
- Monetization links must be associated with existing videos