
#!/bin/bash
set -e

# VibeStream Optimized Setup for Replit
# Efficient initialization without Docker dependencies

PROJECT_NAME="VibeStream"
BASE_DIR="$PWD"
ENV_FILE="$BASE_DIR/.env"

# Color codes for better output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_step() {
    echo -e "${BLUE}[STEP]${NC} $1"
}

# Check if running in Replit
check_environment() {
    log_step "Checking environment..."
    
    if [[ -n "$REPL_ID" ]]; then
        log_info "Running in Replit environment - optimizing for platform"
        DOMAIN="$REPL_SLUG-$REPL_OWNER.replit.app"
    else
        log_warn "Not detected as Replit environment"
        DOMAIN="localhost"
    fi
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is required but not found"
        exit 1
    fi
    
    log_info "Environment check passed"
}

# Create optimized directory structure
create_directories() {
    log_step "Creating optimized directory structure..."
    
    # Essential directories only
    local dirs=(
        "logs"
        "uploads" 
        "instance"
        "static/uploads"
        "static/css"
        "static/js"
        "static/img"
        "crux/data"
        "crux/logs" 
        "crux/temp"
        "migrations/versions"
        "templates/admin"
        "templates/showbox"
        "templates/auth"
        "templates/errors"
        "tests"
        "docs"
    )
    
    for dir in "${dirs[@]}"; do
        mkdir -p "$dir"
        log_info "✓ Created: $dir"
    done
    
    # Create .gitkeep files for empty dirs
    touch logs/.gitkeep uploads/.gitkeep static/uploads/.gitkeep
}

# Generate optimized .env file
create_env_config() {
    log_step "Generating optimized environment configuration..."
    
    # Generate secure secrets
    SECRET_KEY=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
    JWT_SECRET=$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(32))")
    ADMIN_PASSWORD=$(openssl rand -hex 8 2>/dev/null || python3 -c "import secrets; print(secrets.token_hex(8))")
    
    cat > "$ENV_FILE" << EOF
# VibeStream Configuration - Optimized for Replit
PROJECT_NAME=$PROJECT_NAME
ENVIRONMENT=development
DEBUG=True
SECRET_KEY=$SECRET_KEY
DOMAIN=$DOMAIN

# Database Configuration (SQLite for development, PostgreSQL for production)
DATABASE_URL=sqlite:///instance/vibestream.db
REDIS_URL=redis://localhost:6379/0

# Authentication
JWT_SECRET_KEY=$JWT_SECRET
ACCESS_TOKEN_EXPIRE_MINUTES=60
ADMIN_PASSWORD=$ADMIN_PASSWORD

# API Configuration
API_V1_STR=/api/v1
CORS_ORIGINS=["https://$DOMAIN","http://0.0.0.0:5000","http://localhost:5000"]

# Video Hosting APIs
STREAMTAPE_LOGIN=your_streamtape_login
STREAMTAPE_KEY=your_streamtape_key
DOODSTREAM_API_KEY=your_doodstream_key
MIRRORED_API_KEY=your_mirrored_key

# AI & Content Generation
OPENROUTER_API_KEY=your_openrouter_key
OPENROUTER_MODEL=openai/gpt-3.5-turbo

# Monetization
STRIPE_SECRET_KEY=your_stripe_secret
STRIPE_PUBLISHABLE_KEY=your_stripe_publishable
LINKVERTISE_API_KEY=your_linkvertise_key

# Email & Notifications
SENDGRID_API_KEY=your_sendgrid_key
ADMIN_EMAIL=admin@$DOMAIN

# Content Aggregation
EPORNER_API_KEY=your_eporner_key
REDTUBE_API_KEY=your_redtube_key
TUBECORPORATE_API_KEY=your_tubecorporate_key

# Social Media
TWITTER_API_KEY=your_twitter_key
TWITTER_API_SECRET=your_twitter_secret
TELEGRAM_BOT_TOKEN=your_telegram_token

# Application Settings
VIDEOS_PER_PAGE=20
AUTO_SEO_ENABLED=true
MONETIZATION_ENABLED=true
FETCH_INTERVAL_HOURS=24
TRENDING_THRESHOLD=1000
MAX_UPLOAD_SIZE_MB=1024

# Celery Configuration
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1

# Analytics
GOOGLE_ANALYTICS_ID=G-XXXXXXXXXX
SENTRY_DSN=your_sentry_dsn

# Rate Limiting
DEFAULT_RATE_LIMIT=100/minute
UPLOAD_RATE_LIMIT=10/hour
EOF

    log_info "✓ Environment configuration created with secure secrets"
    log_warn "Remember to update API keys in $ENV_FILE"
}

# Initialize database efficiently  
init_database() {
    log_step "Initializing database..."
    
    if [[ -f "init_database.py" ]]; then
        log_info "Running database initialization..."
        python3 init_database.py
    elif [[ -f "master_init.py" ]]; then
        log_info "Running master initialization..."
        python3 master_init.py
    else
        log_warn "No database initialization script found"
    fi
}

# Setup Flask application factory
setup_flask_app() {
    log_step "Setting up Flask application factory..."
    
    # Create main.py if it doesn't exist
    if [[ ! -f "main.py" ]]; then
        cat > main.py << 'EOF'
#!/usr/bin/env python3
"""
VibeStream - Main Application Entry Point
Optimized for Replit deployment
"""
from app import create_app
import os

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
EOF
        log_info "✓ Created main.py"
    fi
}

# Install dependencies efficiently
install_dependencies() {
    log_step "Installing Python dependencies..."
    
    # Create requirements.txt if missing essential packages
    if [[ -f "requirements.txt" ]]; then
        log_info "Installing from requirements.txt..."
        pip install -r requirements.txt --quiet
    else
        log_warn "No requirements.txt found, installing essential packages..."
        pip install flask flask-sqlalchemy celery redis python-dotenv requests --quiet
    fi
    
    log_info "✓ Dependencies installed"
}

# Setup Celery workers
setup_celery() {
    log_step "Setting up Celery workers..."
    
    # Create celery startup script
    cat > scripts/start_celery.sh << 'EOF'
#!/bin/bash
# Start Celery worker in background
celery -A app.tasks.celery_app worker --loglevel=info --detach --pidfile=celery_worker.pid
celery -A app.tasks.celery_app beat --loglevel=info --detach --pidfile=celery_beat.pid
echo "Celery workers started"
EOF
    chmod +x scripts/start_celery.sh
    
    log_info "✓ Celery setup complete"
}

# Create development server script
create_dev_server() {
    log_step "Creating development server script..."
    
    cat > scripts/dev_server.sh << 'EOF'
#!/bin/bash
# VibeStream Development Server
export FLASK_APP=main.py
export FLASK_ENV=development

# Start Redis if available
redis-server --daemonize yes 2>/dev/null || echo "Redis not available"

# Start Celery workers
if [[ -f "scripts/start_celery.sh" ]]; then
    ./scripts/start_celery.sh
fi

# Start Flask application
python3 main.py
EOF
    chmod +x scripts/dev_server.sh
    
    log_info "✓ Development server script created"
}

# Validate setup
validate_setup() {
    log_step "Validating setup..."
    
    local checks=0
    local total=5
    
    # Check essential files
    [[ -f ".env" ]] && ((checks++)) && log_info "✓ Environment configuration"
    [[ -f "main.py" ]] && ((checks++)) && log_info "✓ Main application file"
    [[ -d "app" ]] && ((checks++)) && log_info "✓ Application package"
    [[ -d "templates" ]] && ((checks++)) && log_info "✓ Template directory"
    [[ -d "static" ]] && ((checks++)) && log_info "✓ Static assets directory"
    
    if [[ $checks -eq $total ]]; then
        log_info "✓ Setup validation passed ($checks/$total)"
        return 0
    else
        log_warn "⚠ Setup validation partial ($checks/$total)"
        return 1
    fi
}

# Main execution
main() {
    echo -e "${PURPLE}╔═══════════════════════════════════════════════════╗${NC}"
    echo -e "${PURPLE}║        VibeStream Optimized Setup Script          ║${NC}"
    echo -e "${PURPLE}║            Replit Environment Ready               ║${NC}"
    echo -e "${PURPLE}╚═══════════════════════════════════════════════════╝${NC}"
    echo ""
    
    local start_time=$(date +%s)
    
    check_environment
    create_directories
    create_env_config
    setup_flask_app
    install_dependencies
    init_database
    setup_celery
    create_dev_server
    validate_setup
    
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    echo ""
    echo -e "${GREEN}╔═══════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║              Setup Complete! 🎉                   ║${NC}"
    echo -e "${GREEN}╚═══════════════════════════════════════════════════╝${NC}"
    echo ""
    log_info "Setup completed in ${duration}s"
    echo ""
    echo -e "${BLUE}📋 Quick Start Commands:${NC}"
    echo "  Start development server: ./scripts/dev_server.sh"
    echo "  Run application directly: python3 main.py"
    echo "  Initialize database only: python3 init_database.py"
    echo ""
    echo -e "${BLUE}🔗 Access Points:${NC}"
    echo "  Application: https://$DOMAIN or http://0.0.0.0:5000"
    echo "  Admin Panel: https://$DOMAIN/admin"
    echo "  API Documentation: https://$DOMAIN/api"
    echo ""
    echo -e "${YELLOW}⚠️  Next Steps:${NC}"
    echo "  1. Update API keys in .env file"
    echo "  2. Configure video hosting credentials"
    echo "  3. Test application startup"
    echo "  4. Set up Stripe for monetization"
    echo ""
}

# Execute main function
main "$@"
