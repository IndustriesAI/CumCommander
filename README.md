# Cum Commander - Production-Ready Video Streaming Platform

A modern, scalable adult video streaming platform with premium subscriptions, automated content processing, and AI-powered optimization.

## Architecture Overview

Cum Commander is built with a modular, production-ready architecture:

- **Flask Application Factory**: Proper separation of concerns with blueprints
- **Celery Workers**: Specialized background processing for video, AI, and payment tasks
- **Docker Containerization**: Multi-stage builds with health checks and resource management
- **PostgreSQL + Redis**: Robust data storage and caching
- **Stripe Integration**: Complete payment processing and subscription management
- **AI-Powered Content**: Automated SEO optimization using OpenRouter API

## Quick Start

### Prerequisites
- Docker and Docker Compose
- 8GB+ RAM for full stack
- API keys for Stripe, OpenRouter, and video hosting services

### Installation

1. **Clone and setup environment**:
```bash
git clone <repository>
cd cum-commander
cp .env.example .env
# Edit .env with your API keys
```

2. **Start the platform**:
```bash
make setup
```

3. **Access the application**:
- Web Interface: http://localhost:5000
- Admin Panel: http://localhost:5000/admin/dashboard
- Default login: `admin` / `admin123`

## Project Structure

```
cum-commander/
├── app/                      # Main application package
│   ├── __init__.py          # Application factory
│   ├── config.py            # Configuration management
│   ├── cli.py               # Command line interface
│   ├── models/              # Database models
│   ├── main/                # Main routes blueprint
│   ├── auth/                # Authentication blueprint
│   ├── admin/               # Admin panel blueprint
│   ├── api/                 # API endpoints blueprint
│   ├── monetization/        # Stripe integration blueprint
│   └── tasks/               # Celery task definitions
├── templates/               # Jinja2 templates
├── static/                  # Static assets
├── scripts/                 # Deployment and utility scripts
├── nginx/                   # Nginx configuration
├── docker-compose.yml       # Development configuration
├── docker-compose.prod.yml  # Production configuration
├── Dockerfile               # Multi-stage container build
└── Makefile                 # Management commands
```

## Key Features

### 🎥 Video Management
- Automated content acquisition from multiple sources (EPorner, RedTube, etc.)
- Multi-provider video hosting (StreamTape, DoodStream, Mirrored.to)
- AI-powered SEO optimization for titles and descriptions
- Thumbnail generation and video processing pipeline

### 💰 Monetization
- **Subscription Plans**: Monthly ($19.99), Yearly ($199.99), VIP ($49.99)
- **Pay-Per-View**: Individual video purchases ($2.99-$9.99)
- **Stripe Integration**: Secure payment processing with webhooks
- **Premium Content Protection**: Paywall system with access control

### 🔧 Technical Excellence
- **Scalable Architecture**: Microservices with specialized Celery workers
- **Production Ready**: Docker containers with health checks and monitoring
- **Background Processing**: Video upload, AI optimization, payment processing
- **Database Optimization**: Indexed PostgreSQL with Redis caching
- **Security**: HTTPS, CSRF protection, secure session management

## Development

### Available Commands
```bash
# Development
make start          # Start all services
make stop           # Stop all services
make logs           # View logs
make shell          # Application shell

# Database
make db-init        # Initialize with sample data
make db-migrate     # Run migrations
make db-backup      # Backup database

# Maintenance
make test           # Run test suite
make clean          # Clean containers
make deploy         # Production deployment
```

### Environment Configuration

Essential environment variables in `.env`:

```bash
# Security
SECRET_KEY=your-secret-key-here
POSTGRES_PASSWORD=secure-database-password

# Stripe (Required for payments)
STRIPE_SECRET_KEY=sk_test_your_stripe_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret

# AI Services (Required for SEO)
OPENROUTER_API_KEY=sk-or-your-openrouter-key

# Video Hosting (Required for uploads)
STREAMTAPE_KEY=your-streamtape-key
STREAMTAPE_LOGIN=your-streamtape-login
DOODSTREAM_API_KEY=your-doodstream-key
MIRRORED_API_KEY=your-mirrored-key
```

## Deployment

### Production Deployment

1. **Configure production environment**:
```bash
# Set production environment variables
export POSTGRES_PASSWORD=secure-prod-password
export SECRET_KEY=secure-production-secret-key
# ... set all required API keys
```

2. **Deploy with optimized containers**:
```bash
make deploy
```

3. **Monitor deployment**:
```bash
make prod-status    # Check service health
make prod-logs      # View production logs
```

### Docker Services

The production deployment includes:

- **web**: Main Flask application (Gunicorn + workers)
- **worker-video**: Video processing and uploads
- **worker-ai**: AI content optimization  
- **worker-payments**: Payment processing
- **beat**: Scheduled task management
- **db**: PostgreSQL with optimized configuration
- **redis**: Caching and message broker
- **nginx**: Reverse proxy with SSL termination

## Monitoring & Maintenance

### Health Checks
- Application: `GET /health`
- Readiness: `GET /ready` 
- Metrics: `GET /metrics`

### Celery Management
```bash
make celery-status  # Worker status
make celery-tasks   # Active tasks
make stats          # Overall platform stats
```

### Performance Optimization
- Resource limits configured for each service
- Database indexes for high-traffic queries
- Redis caching for session and temporary data
- Nginx static file serving and compression

## API Integration

### External Content Sources
- **EPorner API**: Automated video fetching
- **RedTube API**: Content acquisition  
- **Multiple hosting providers**: Redundant video storage

### Payment Processing
- **Stripe Subscriptions**: Recurring billing
- **Stripe Checkout**: Secure payment flow
- **Webhooks**: Real-time payment updates

### AI Services
- **OpenRouter**: GPT-4 content optimization
- **Automated SEO**: Title and description generation
- **Content categorization**: Smart tagging system

## Security Features

- HTTPS enforcement with Nginx
- CSRF protection on all forms
- Secure session management
- Rate limiting on API endpoints
- Input validation and sanitization
- Database connection security
- Container isolation

## Support & Documentation

- **Architecture**: See `docs/ARCHITECTURE.md`
- **API Reference**: See `docs/API.md`
- **Database Schema**: See `docs/DATABASE.md`
- **Business Documentation**: See `docs/BUSINESS_PLAN.md`

## License

Proprietary - All rights reserved.

---

**Built with modern DevOps practices and production-ready architecture for scalable adult entertainment platforms.**