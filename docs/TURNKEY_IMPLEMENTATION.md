
# Turnkey AI Porn Video App Implementation Guide

## Overview
This guide provides complete instructions for deploying and operating the VibeStream platform as a turnkey AI-powered adult video application using Mirrored.it for video hosting.

## Features
- **Automated Content Processing**: Celery-based background video processing
- **AI-Powered SEO**: OpenRouter integration for title/description optimization
- **Video Hosting**: Mirrored.it integration for reliable video hosting
- **Admin Dashboard**: Complete management interface
- **Monetization**: Built-in ad system and premium features
- **Analytics**: Real-time statistics and performance tracking

## Prerequisites
- Python 3.11+
- Redis server
- Valid API keys (OpenRouter, Mirrored.it, content APIs)

## Quick Start

### 1. Make Setup Script Executable
```bash
chmod +x scripts/turnkey_mirrored_setup.sh
```

### 2. Run Automated Setup
```bash
./scripts/turnkey_mirrored_setup.sh
```

### 3. Configure API Keys
Edit the `.env` file with your actual API credentials:
```env
OPENROUTER_API_KEY=sk-or-v1-your-actual-key
MIRRORED_API_KEY=your-mirrored-api-key
MIRRORED_USER_ID=your-mirrored-user-id
EPORNER_API_KEY=your-eporner-key
```

### 4. Access Your Application
- **Frontend**: http://0.0.0.0:5000
- **Admin Panel**: http://0.0.0.0:5000/admin
- **API Documentation**: http://0.0.0.0:5000/api

## Configuration Guide

### Environment Variables
| Variable | Description | Required |
|----------|-------------|----------|
| `OPENROUTER_API_KEY` | AI service for SEO optimization | Yes |
| `MIRRORED_API_KEY` | Video hosting service key | Yes |
| `MIRRORED_USER_ID` | Your Mirrored.it user ID | Yes |
| `EPORNER_API_KEY` | Content source API | Optional |
| `DATABASE_URL` | Database connection string | Auto-configured |
| `REDIS_URL` | Redis connection string | Auto-configured |

### Content Processing Settings
```env
MAX_VIDEOS_PER_BATCH=50
PROCESSING_DELAY_SECONDS=2
AUTO_UPLOAD_ENABLED=true
AUTO_SEO_ENABLED=true
```

## Administrative Tasks

### Starting Services
```bash
# Start all services
./scripts/turnkey_mirrored_setup.sh

# Start individual components
redis-server --daemonize yes
celery -A tasks.celery_app worker --loglevel=info --detach
gunicorn --bind 0.0.0.0:5000 main:app
```

### Monitoring
```bash
# View application logs
tail -f crux/logs/app.log

# Monitor Celery tasks
celery -A tasks.celery_app flower --port=5555

# Check Redis status
redis-cli ping
```

### Stopping Services
```bash
# Stop all services
pkill -f gunicorn
pkill -f celery
pkill -f redis-server
```

## Content Management

### Video Processing Pipeline
1. **Content Collection**: Fetch videos from EPorner/other APIs
2. **AI Enhancement**: OpenRouter optimizes titles and descriptions
3. **Upload to Mirrored.it**: Automated video hosting
4. **Database Update**: Store optimized metadata
5. **Frontend Display**: Videos appear with monetization

### Admin Panel Features
- **Dashboard**: Overview of stats and recent activity
- **Video Management**: Upload, edit, and organize content
- **Queue Monitoring**: Track processing status
- **Settings**: Configure APIs and processing parameters
- **Analytics**: View performance metrics

## API Integration

### Mirrored.it Upload Process
```python
# Automated through the processing pipeline
video_url = upload_to_mirrored(video_file, metadata)
```

### AI SEO Optimization
```python
# Automatic via OpenRouter integration
optimized_title = ai_service.optimize_title(original_title)
optimized_description = ai_service.generate_description(video_metadata)
```

## Monetization Features

### Built-in Ad System
- Floating overlay ads
- Interstitial advertisements
- Video pre-roll/mid-roll ads
- Custom ad placement zones

### Premium Features
- Ad-free viewing
- HD video access
- Exclusive content
- Download capabilities

## Troubleshooting

### Common Issues

**1. API Connection Errors**
- Verify API keys are correct in `.env`
- Check network connectivity
- Ensure API quotas are not exceeded

**2. Video Upload Failures**
- Confirm Mirrored.it credentials are valid
- Check video file format compatibility
- Verify sufficient storage quota

**3. Celery Worker Issues**
- Restart Redis: `sudo systemctl restart redis`
- Clear task queue: `celery -A tasks.celery_app purge`
- Check worker logs: `celery -A tasks.celery_app events`

**4. Database Issues**
- Recreate database: `python3 recreate_db.py`
- Run migrations: `python3 migrate_db.py`

### Performance Optimization

**1. Redis Configuration**
```bash
# Optimize Redis for video processing
redis-cli CONFIG SET maxmemory 1gb
redis-cli CONFIG SET maxmemory-policy allkeys-lru
```

**2. Celery Workers**
```bash
# Scale workers based on CPU cores
celery -A tasks.celery_app worker --concurrency=4
```

**3. Database Optimization**
```python
# Enable SQLite optimizations
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA cache_size=1000000;
```

## Security Considerations

### API Security
- Use environment variables for all API keys
- Implement rate limiting
- Validate all input data
- Use HTTPS in production

### Content Security
- Implement content filtering
- Age verification systems
- DMCA compliance tools
- User reporting mechanisms

## Deployment on Replit

### Production Setup
1. Configure environment variables in Replit Secrets
2. Use the deployment target for scaling
3. Monitor resource usage
4. Implement logging and error tracking

### Scaling Considerations
- Monitor memory usage for video processing
- Optimize database queries
- Implement caching strategies
- Use CDN for static assets

## Support and Maintenance

### Regular Tasks
- Monitor API usage and quotas
- Clean up temporary files
- Backup database regularly
- Update dependencies

### Monitoring Metrics
- Video processing success rate
- API response times
- User engagement metrics
- Revenue tracking

## License and Compliance

### Legal Considerations
- Ensure compliance with local laws
- Implement proper age verification
- Maintain DMCA compliance
- Follow platform-specific guidelines

### Content Guidelines
- Verify content licensing
- Implement content moderation
- Maintain quality standards
- Follow ethical guidelines

---

For additional support or customization requests, refer to the admin panel documentation or contact technical support.
