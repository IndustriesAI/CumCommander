
#!/bin/bash

# Turnkey AI Porn Video App - Mirrored.it Only Setup
set -e

echo "🚀 Setting up Turnkey AI Porn Video App with Mirrored.it integration..."

# Check required tools
check_dependencies() {
    echo "📋 Checking dependencies..."
    
    if ! command -v python3 &> /dev/null; then
        echo "❌ Python 3 is required"
        exit 1
    fi
    
    if ! command -v redis-server &> /dev/null; then
        echo "❌ Redis is required"
        exit 1
    fi
    
    echo "✅ Dependencies check passed"
}

# Setup environment
setup_environment() {
    echo "⚙️ Setting up environment..."
    
    # Create required directories
    mkdir -p uploads crux/data crux/logs crux/temp
    
    # Setup environment variables
    if [ ! -f .env ]; then
        echo "📝 Creating .env file..."
        cat > .env << 'EOF'
# Database
DATABASE_URL=sqlite:///instance/vibestream.db
REDIS_URL=redis://localhost:6379/0

# API Keys (REQUIRED - Replace with your actual keys)
OPENROUTER_API_KEY=your_openrouter_api_key_here
MIRRORED_API_KEY=your_mirrored_api_key_here
MIRRORED_USER_ID=your_mirrored_user_id_here

# Content APIs
EPORNER_API_KEY=your_eporner_key_here
PORNHUB_API_KEY=your_pornhub_key_here

# App Configuration
SECRET_KEY=your_secret_key_here
SESSION_SECRET=your_session_secret_here
FLASK_ENV=production
FLASK_DEBUG=false

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# AI Configuration
AI_PROVIDER=openrouter
AI_MODEL=anthropic/claude-3-haiku

# Content Processing
MAX_VIDEOS_PER_BATCH=50
PROCESSING_DELAY_SECONDS=2
AUTO_UPLOAD_ENABLED=true
AUTO_SEO_ENABLED=true
EOF
        echo "⚠️  Please update the API keys in .env file before continuing"
    fi
}

# Install Python dependencies
install_dependencies() {
    echo "📦 Installing Python dependencies..."
    pip install -r requirements.txt
}

# Initialize database
setup_database() {
    echo "🗄️ Setting up database..."
    python3 init_db.py
    python3 add_sample_videos.py
}

# Start Redis if not running
start_redis() {
    echo "🔧 Starting Redis..."
    if ! pgrep redis-server > /dev/null; then
        redis-server --daemonize yes --port 6379
        sleep 2
    fi
    echo "✅ Redis is running"
}

# Start Celery worker
start_celery() {
    echo "🔄 Starting Celery worker..."
    celery -A tasks.celery_app worker --loglevel=info --detach
    echo "✅ Celery worker started"
}

# Start application
start_application() {
    echo "🌐 Starting application..."
    gunicorn --bind 0.0.0.0:5000 --workers 2 --timeout 120 --daemon main:app
    echo "✅ Application started on http://0.0.0.0:5000"
}

# Display status
show_status() {
    echo ""
    echo "🎉 Turnkey AI Porn Video App is now running!"
    echo ""
    echo "📊 Access Points:"
    echo "  - Main App: http://0.0.0.0:5000"
    echo "  - Admin Panel: http://0.0.0.0:5000/admin"
    echo "  - API Docs: http://0.0.0.0:5000/api"
    echo ""
    echo "🔧 Management Commands:"
    echo "  - View logs: tail -f crux/logs/app.log"
    echo "  - Stop services: pkill -f gunicorn && pkill -f celery"
    echo "  - Restart: ./scripts/turnkey_mirrored_setup.sh"
    echo ""
    echo "⚠️  Remember to:"
    echo "  1. Update API keys in .env file"
    echo "  2. Configure Mirrored.it credentials"
    echo "  3. Test video upload functionality"
}

# Main execution
main() {
    echo "🚀 Turnkey AI Porn Video App Setup Starting..."
    
    check_dependencies
    setup_environment
    install_dependencies
    setup_database
    start_redis
    start_celery
    start_application
    show_status
    
    echo "✅ Setup completed successfully!"
}

# Run main function
main "$@"
