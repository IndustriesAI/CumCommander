#!/bin/bash
# Production deployment script for Cum Commander

set -e

echo "🚀 Starting Cum Commander deployment..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs uploads nginx/ssl static/uploads

# Set permissions
echo "🔐 Setting permissions..."
chmod 755 logs uploads static/uploads
chmod 600 nginx/ssl/* 2>/dev/null || echo "⚠️  SSL certificates not found - HTTPS will not work"

# Check environment variables
echo "🔍 Checking environment variables..."
if [ -z "$STRIPE_SECRET_KEY" ]; then
    echo "⚠️  STRIPE_SECRET_KEY not set - payment processing will not work"
fi

if [ -z "$OPENROUTER_API_KEY" ]; then
    echo "⚠️  OPENROUTER_API_KEY not set - AI features will not work"
fi

if [ -z "$SECRET_KEY" ]; then
    echo "⚠️  SECRET_KEY not set - using default (INSECURE for production)"
fi

# Build and start services
echo "🏗️  Building Docker images..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database..."
sleep 10

# Run database migrations
echo "🗄️  Running database migrations..."
docker-compose exec web flask db upgrade || echo "⚠️  Migration failed - database may not be initialized"

# Check service health
echo "🏥 Checking service health..."
sleep 5

# Check web service
if curl -f http://localhost:5000/health >/dev/null 2>&1; then
    echo "✅ Web service is healthy"
else
    echo "❌ Web service is not responding"
fi

# Check database
if docker-compose exec db pg_isready -U cumcommander >/dev/null 2>&1; then
    echo "✅ Database is healthy"
else
    echo "❌ Database is not ready"
fi

# Check Redis
if docker-compose exec redis redis-cli ping >/dev/null 2>&1; then
    echo "✅ Redis is healthy"
else
    echo "❌ Redis is not responding"
fi

# Check Celery workers
echo "🔍 Checking Celery workers..."
docker-compose exec worker-video celery -A app.tasks.celery inspect ping >/dev/null 2>&1 && echo "✅ Video worker is healthy" || echo "❌ Video worker is not responding"
docker-compose exec worker-ai celery -A app.tasks.celery inspect ping >/dev/null 2>&1 && echo "✅ AI worker is healthy" || echo "❌ AI worker is not responding"
docker-compose exec worker-payments celery -A app.tasks.celery inspect ping >/dev/null 2>&1 && echo "✅ Payment worker is healthy" || echo "❌ Payment worker is not responding"

echo ""
echo "🎉 Deployment complete!"
echo ""
echo "📍 Access your application at:"
echo "   • HTTP:  http://localhost:5000"
echo "   • HTTPS: https://localhost (if SSL certificates are configured)"
echo ""
echo "🔧 Management commands:"
echo "   • View logs:        docker-compose logs -f"
echo "   • Stop services:    docker-compose down"
echo "   • Restart:          docker-compose restart"
echo "   • Database shell:   docker-compose exec db psql -U cumcommander -d cumcommander"
echo "   • App shell:        docker-compose exec web flask shell"
echo ""
echo "📊 Monitor Celery workers:"
echo "   • Worker status:    docker-compose exec worker-video celery -A app.tasks.celery inspect stats"
echo "   • Active tasks:     docker-compose exec worker-video celery -A app.tasks.celery inspect active"
echo ""