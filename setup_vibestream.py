
"""
VibeStream - Complete Setup and Validation Script
Handles environment setup, API validation, and system readiness checks
"""
import os
import sys
import requests
import subprocess
import json
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class VibeStreamSetup:
    def __init__(self):
        self.required_dirs = ['logs', 'uploads', 'instance', 'static/uploads', 'crux/data', 'crux/logs', 'crux/temp']
        self.critical_env_vars = {
            'OPENROUTER_API_KEY': 'AI content optimization',
            'STREAMTAPE_LOGIN': 'Video hosting',
            'STREAMTAPE_KEY': 'Video hosting'
        }
        self.optional_env_vars = {
            'STRIPE_SECRET_KEY': 'Payment processing',
            'EPORNER_API_KEY': 'Content aggregation',
            'MIRRORED_API_KEY': 'Alternative video hosting',
            'SENDGRID_API_KEY': 'Email marketing'
        }
    
    def create_directories(self):
        """Create required directories"""
        logger.info("📁 Creating required directories...")
        for directory in self.required_dirs:
            os.makedirs(directory, exist_ok=True)
            logger.info(f"  ✅ {directory}")
        return True
    
    def check_environment_variables(self):
        """Check environment variables and API keys"""
        logger.info("🔑 Checking environment variables...")
        
        missing_critical = []
        missing_optional = []
        
        # Check critical variables
        for var, purpose in self.critical_env_vars.items():
            if not os.environ.get(var):
                missing_critical.append(f"{var} ({purpose})")
            else:
                logger.info(f"  ✅ {var} configured")
        
        # Check optional variables
        for var, purpose in self.optional_env_vars.items():
            if not os.environ.get(var):
                missing_optional.append(f"{var} ({purpose})")
            else:
                logger.info(f"  ✅ {var} configured")
        
        if missing_critical:
            logger.error("❌ Missing critical environment variables:")
            for var in missing_critical:
                logger.error(f"    - {var}")
            return False
        
        if missing_optional:
            logger.warning("⚠️ Missing optional environment variables:")
            for var in missing_optional:
                logger.warning(f"    - {var}")
        
        return True
    
    def validate_api_keys(self):
        """Validate API keys by making test requests"""
        logger.info("🔍 Validating API keys...")
        
        valid_apis = []
        invalid_apis = []
        
        # Test OpenRouter API
        openrouter_key = os.environ.get('OPENROUTER_API_KEY')
        if openrouter_key:
            try:
                headers = {
                    'Authorization': f'Bearer {openrouter_key}',
                    'Content-Type': 'application/json'
                }
                response = requests.get('https://openrouter.ai/api/v1/models', headers=headers, timeout=10)
                if response.status_code == 200:
                    valid_apis.append("OpenRouter AI")
                    logger.info("  ✅ OpenRouter API key valid")
                else:
                    invalid_apis.append("OpenRouter AI")
                    logger.error("  ❌ OpenRouter API key invalid")
            except Exception as e:
                invalid_apis.append("OpenRouter AI")
                logger.error(f"  ❌ OpenRouter API test failed: {e}")
        
        # Test StreamTape API
        streamtape_login = os.environ.get('STREAMTAPE_LOGIN')
        streamtape_key = os.environ.get('STREAMTAPE_KEY')
        if streamtape_login and streamtape_key:
            try:
                url = f"https://api.streamtape.com/file/listfolder?login={streamtape_login}&key={streamtape_key}"
                response = requests.get(url, timeout=10)
                data = response.json()
                if data.get('status') == 200:
                    valid_apis.append("StreamTape")
                    logger.info("  ✅ StreamTape API credentials valid")
                else:
                    invalid_apis.append("StreamTape")
                    logger.error("  ❌ StreamTape API credentials invalid")
            except Exception as e:
                invalid_apis.append("StreamTape")
                logger.error(f"  ❌ StreamTape API test failed: {e}")
        
        return len(invalid_apis) == 0
    
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        logger.info("📦 Checking dependencies...")
        
        required_packages = [
            'flask', 'sqlalchemy', 'celery', 'redis', 'requests', 
            'openai', 'stripe', 'gunicorn', 'psycopg2-binary'
        ]
        
        missing_packages = []
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                logger.info(f"  ✅ {package}")
            except ImportError:
                missing_packages.append(package)
                logger.error(f"  ❌ {package}")
        
        if missing_packages:
            logger.error("❌ Missing required packages. Install with:")
            logger.error(f"pip install {' '.join(missing_packages)}")
            return False
        
        return True
    
    def test_database_connection(self):
        """Test database connection"""
        logger.info("🗄️ Testing database connection...")
        
        try:
            from config import get_config
            config_class = get_config()
            db_url = config_class.DATABASE_URL
            
            if db_url.startswith('sqlite:///'):
                # For SQLite, just check if directory exists
                db_path = db_url.replace('sqlite:///', '')
                db_dir = os.path.dirname(db_path)
                if db_dir and not os.path.exists(db_dir):
                    os.makedirs(db_dir, exist_ok=True)
                logger.info("  ✅ SQLite database path ready")
                return True
            
            elif db_url.startswith('postgresql://'):
                # For PostgreSQL, test connection
                import psycopg2
                from urllib.parse import urlparse
                
                parsed = urlparse(db_url)
                try:
                    conn = psycopg2.connect(
                        host=parsed.hostname,
                        port=parsed.port or 5432,
                        database=parsed.path[1:],
                        user=parsed.username,
                        password=parsed.password
                    )
                    conn.close()
                    logger.info("  ✅ PostgreSQL connection successful")
                    return True
                except Exception as e:
                    logger.error(f"  ❌ PostgreSQL connection failed: {e}")
                    return False
            
        except Exception as e:
            logger.error(f"  ❌ Database connection test failed: {e}")
            return False
    
    def test_redis_connection(self):
        """Test Redis connection"""
        logger.info("🔴 Testing Redis connection...")
        
        try:
            import redis
            from config import get_config
            config_class = get_config()
            
            r = redis.from_url(config_class.REDIS_URL)
            r.ping()
            logger.info("  ✅ Redis connection successful")
            return True
        except Exception as e:
            logger.error(f"  ❌ Redis connection failed: {e}")
            logger.info("  💡 Start Redis with: redis-server --daemonize yes")
            return False
    
    def create_env_template(self):
        """Create .env template if it doesn't exist"""
        if not os.path.exists('.env'):
            logger.info("📝 Creating .env template...")
            try:
                with open('.env.example', 'r') as template:
                    content = template.read()
                with open('.env', 'w') as env_file:
                    env_file.write(content)
                logger.info("  ✅ .env file created from template")
                logger.warning("  ⚠️ Please update .env with your actual API keys")
                return True
            except Exception as e:
                logger.error(f"  ❌ Failed to create .env file: {e}")
                return False
        return True
    
    def run_setup(self):
        """Run complete setup process"""
        logger.info("🚀 Starting VibeStream setup...")
        
        steps = [
            ("Create directories", self.create_directories),
            ("Create .env template", self.create_env_template),
            ("Check dependencies", self.check_dependencies),
            ("Check environment variables", self.check_environment_variables),
            ("Test database connection", self.test_database_connection),
            ("Test Redis connection", self.test_redis_connection),
            ("Validate API keys", self.validate_api_keys)
        ]
        
        passed_steps = 0
        failed_steps = []
        
        for step_name, step_func in steps:
            try:
                if step_func():
                    passed_steps += 1
                else:
                    failed_steps.append(step_name)
            except Exception as e:
                logger.error(f"❌ {step_name} failed with exception: {e}")
                failed_steps.append(step_name)
        
        # Summary
        logger.info("\n" + "="*50)
        logger.info("📊 SETUP SUMMARY")
        logger.info("="*50)
        logger.info(f"✅ Passed: {passed_steps}/{len(steps)} steps")
        
        if failed_steps:
            logger.warning(f"❌ Failed: {', '.join(failed_steps)}")
            
            if "Check environment variables" in failed_steps:
                logger.info("\n🔧 NEXT STEPS:")
                logger.info("1. Update .env file with your API keys")
                logger.info("2. Get OpenRouter API key: https://openrouter.ai/keys")
                logger.info("3. Get StreamTape credentials: https://streamtape.com/api")
                logger.info("4. Re-run setup: python setup_vibestream.py")
            
            return False
        else:
            logger.info("🎉 Setup completed successfully!")
            logger.info("\n🚀 READY TO LAUNCH:")
            logger.info("1. Initialize database: python init_database.py")
            logger.info("2. Start application: python main.py")
            logger.info("3. Access admin panel: http://0.0.0.0:5000/admin")
            return True

if __name__ == "__main__":
    setup = VibeStreamSetup()
    success = setup.run_setup()
    sys.exit(0 if success else 1)
