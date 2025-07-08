
#!/usr/bin/env python3
"""
VibeStream Startup Script
Comprehensive initialization and health check
"""
import os
import sys
import logging
import traceback
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def ensure_directories():
    """Ensure all required directories exist"""
    directories = [
        'instance',
        'logs',
        'uploads',
        'static/uploads',
        'crux/temp',
        'crux/data',
        'crux/logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        logger.info(f"✅ Directory ensured: {directory}")

def check_environment():
    """Check environment variables"""
    required_vars = {
        'SECRET_KEY': 'Application secret key',
        'DATABASE_URL': 'Database connection URL'
    }
    
    optional_vars = {
        'STREAMTAPE_LOGIN': 'StreamTape API login',
        'STREAMTAPE_KEY': 'StreamTape API key',
        'OPENROUTER_API_KEY': 'OpenRouter AI API key',
        'REDIS_URL': 'Redis connection URL'
    }
    
    missing_required = []
    for var, desc in required_vars.items():
        if not os.environ.get(var):
            missing_required.append(f"{var} ({desc})")
    
    if missing_required:
        logger.warning("⚠️ Missing environment variables:")
        for var in missing_required:
            logger.warning(f"  - {var}")
    
    missing_optional = []
    for var, desc in optional_vars.items():
        if not os.environ.get(var):
            missing_optional.append(f"{var} ({desc})")
        else:
            logger.info(f"✅ {var} configured")
    
    if missing_optional:
        logger.info("ℹ️ Optional environment variables not set:")
        for var in missing_optional:
            logger.info(f"  - {var}")

def initialize_application():
    """Initialize the complete application"""
    try:
        logger.info("🚀 Initializing VibeStream application...")
        
        # Create Flask app
        from app import create_app
        app = create_app()
        
        with app.app_context():
            # Initialize database
            from backend.models import init_db
            init_db(app)
            
            # Initialize Crux framework
            from crux import initialize_crux
            initialize_crux(app)
            
            logger.info("✅ Application initialized successfully")
            return app
            
    except Exception as e:
        logger.error(f"❌ Application initialization failed: {e}")
        traceback.print_exc()
        return None

def run_health_checks(app):
    """Run comprehensive health checks"""
    logger.info("🔍 Running health checks...")
    
    checks = []
    
    # Database check
    try:
        with app.app_context():
            from backend.models import User, Video, get_model_stats
            stats = get_model_stats()
            checks.append(("Database", "✅", f"Connected, {sum(stats.values())} total records"))
    except Exception as e:
        checks.append(("Database", "❌", str(e)))
    
    # Crux framework check
    try:
        from crux import get_crux_status
        status = get_crux_status()
        checks.append(("Crux Framework", "✅" if status['status'] == 'operational' else "❌", status['status']))
    except Exception as e:
        checks.append(("Crux Framework", "❌", str(e)))
    
    # HClips collector check
    try:
        from crux.collectors.hclips_collector import HClipsCollector
        collector = HClipsCollector()
        checks.append(("HClips Collector", "✅", "Initialized"))
    except Exception as e:
        checks.append(("HClips Collector", "❌", str(e)))
    
    # API endpoints check
    try:
        from backend.api.v1 import bp
        checks.append(("API Endpoints", "✅", "Loaded"))
    except Exception as e:
        checks.append(("API Endpoints", "❌", str(e)))
    
    # Display results
    logger.info("📊 Health Check Results:")
    for component, status, message in checks:
        logger.info(f"  {status} {component}: {message}")
    
    return all(check[1] == "✅" for check in checks)

def main():
    """Main startup function"""
    logger.info("🎬 VibeStream - Fully Automated Video Platform")
    logger.info("=" * 60)
    
    # Step 1: Setup
    ensure_directories()
    check_environment()
    
    # Step 2: Initialize application
    app = initialize_application()
    if not app:
        logger.error("❌ Application initialization failed")
        return 1
    
    # Step 3: Health checks
    healthy = run_health_checks(app)
    if not healthy:
        logger.warning("⚠️ Some health checks failed, but continuing...")
    
    # Step 4: Start application
    logger.info("🌟 Starting VibeStream application...")
    logger.info(f"🌐 Access at: http://0.0.0.0:5000")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        logger.info("👋 Application shutdown requested")
    except Exception as e:
        logger.error(f"❌ Application error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
