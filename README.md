# VibeStream - Video Content Platform

VibeStream is a comprehensive video content aggregation and monetization platform leveraging advanced technologies to enhance user discovery, engagement, and content performance.

## Features

- **Content Management**: Easily upload, process, and manage video content
- **Monetization Tools**: Multiple options for content monetization
- **Social Media Integration**: Auto-posting to popular social media platforms
- **Email Marketing**: Create drip campaigns for subscriber engagement
- **Advanced Analytics**: Track video performance and audience insights
- **AI-powered Enhancement**: Auto-generated captions and metadata enhancement
- **Geo-targeted Content**: Optimize content delivery based on location

## Architecture

VibeStream is built using a microservices architecture with the following components:

### Frontend
- React.js with TypeScript for type safety
- Next.js for server-side rendering
- TailwindCSS for styling
- VideoJS for video playback

### Backend
- Python Flask for the API server
- PostgreSQL for relational data storage
- Redis for caching and analytics
- Celery for background task processing

### AI Components
- OpenAI integration for captions and metadata enhancement
- Custom recommendation engine for content discovery

### Deployment
- Docker containers for service isolation
- Kubernetes for orchestration
- CI/CD pipeline for automated deployments

## Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- PostgreSQL 13+
- Redis 6+

### Installation

1. Clone the repository
```
git clone https://github.com/yourusername/vibestream.git
cd vibestream
```

2. Install Python dependencies
```
pip install -r requirements.txt
```

3. Set up the database
```
python create_tables.py
```

4. Start the application
```
python run.py
```

5. Visit `http://localhost:5000` in your browser

## API Reference

The VibeStream API provides endpoints for:

- Video management
- User authentication
- Content monetization
- Analytics reporting
- Social media integration

For detailed API documentation, see the [API Reference](docs/api.md).

## Environment Variables

VibeStream requires the following environment variables:

```
DATABASE_URL=postgresql://user:password@localhost/vibestream
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your_secret_key
STREAMTAPE_LOGIN=your_streamtape_login
STREAMTAPE_KEY=your_streamtape_key
SENDGRID_API_KEY=your_sendgrid_key
OPENAI_API_KEY=your_openai_key
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Thanks to all the open-source libraries that made this project possible
- Special thanks to the beta testers who provided valuable feedback