
#!/usr/bin/env python3
"""
VibeStream Configuration Optimizer
Optimizes app configuration for production deployment
"""
import os
import json
import secrets
from pathlib import Path

class ConfigOptimizer:
    def __init__(self):
        self.base_dir = Path.cwd()
        self.env_file = self.base_dir / ".env"
        self.config_updates = {}
        
    def optimize_database_config(self):
        """Optimize database configuration based on environment"""
        if os.getenv('REPL_ID'):
            # Replit environment - use PostgreSQL for production
            db_url = f"postgresql://postgres:password@db.{os.getenv('REPL_SLUG')}.replit.dev:5432/vibestream"
        else:
            # Local development - use SQLite
            db_url = "sqlite:///instance/vibestream.db"
            
        self.config_updates['DATABASE_URL'] = db_url
        print(f"✓ Database URL optimized: {db_url}")
        
    def optimize_redis_config(self):
        """Configure Redis for caching and Celery"""
        if os.getenv('REPL_ID'):
            redis_url = f"redis://default:password@redis.{os.getenv('REPL_SLUG')}.replit.dev:6379"
        else:
            redis_url = "redis://localhost:6379/0"
            
        self.config_updates['REDIS_URL'] = redis_url
        self.config_updates['CELERY_BROKER_URL'] = redis_url
        print(f"✓ Redis configuration optimized")
        
    def optimize_security_config(self):
        """Generate secure secrets and optimize security settings"""
        self.config_updates.update({
            'SECRET_KEY': secrets.token_hex(32),
            'JWT_SECRET_KEY': secrets.token_hex(32),
            'ADMIN_PASSWORD': secrets.token_urlsafe(12)
        })
        print("✓ Security configuration optimized with new secrets")
        
    def optimize_api_limits(self):
        """Configure API rate limits and optimization settings"""
        self.config_updates.update({
            'DEFAULT_RATE_LIMIT': '200/minute',
            'UPLOAD_RATE_LIMIT': '20/hour',
            'MAX_UPLOAD_SIZE_MB': '2048',
            'VIDEOS_PER_PAGE': '24',
            'TRENDING_THRESHOLD': '500'
        })
        print("✓ API limits optimized for performance")
        
    def optimize_monetization_config(self):
        """Configure monetization and payment settings"""
        self.config_updates.update({
            'MONETIZATION_ENABLED': 'true',
            'PAYMENT_GATEWAY': 'stripe',
            'SUBSCRIPTION_PLANS': json.dumps({
                'basic': {'price': 9.99, 'features': ['ad_free', 'hd_videos']},
                'premium': {'price': 19.99, 'features': ['ad_free', 'hd_videos', 'downloads', 'exclusive_content']},
                'vip': {'price': 49.99, 'features': ['all_features', 'early_access', 'custom_requests']}
            })
        })
        print("✓ Monetization configuration optimized")
        
    def optimize_content_config(self):
        """Configure content processing and AI settings"""
        self.config_updates.update({
            'AUTO_SEO_ENABLED': 'true',
            'AI_CONTENT_GENERATION': 'true',
            'FETCH_INTERVAL_HOURS': '12',
            'AUTO_CATEGORIZATION': 'true',
            'THUMBNAIL_GENERATION': 'true',
            'CONTENT_MODERATION': 'true'
        })
        print("✓ Content processing configuration optimized")
        
    def apply_optimizations(self):
        """Apply all optimizations to environment file"""
        if not self.env_file.exists():
            print("❌ .env file not found. Run setup script first.")
            return False
            
        # Read existing env file
        with open(self.env_file, 'r') as f:
            lines = f.readlines()
            
        # Update configurations
        updated_lines = []
        updated_keys = set()
        
        for line in lines:
            if '=' in line and not line.strip().startswith('#'):
                key = line.split('=')[0].strip()
                if key in self.config_updates:
                    updated_lines.append(f"{key}={self.config_updates[key]}\n")
                    updated_keys.add(key)
                else:
                    updated_lines.append(line)
            else:
                updated_lines.append(line)
                
        # Add new configurations
        for key, value in self.config_updates.items():
            if key not in updated_keys:
                updated_lines.append(f"{key}={value}\n")
                
        # Write back to file
        with open(self.env_file, 'w') as f:
            f.writelines(updated_lines)
            
        print(f"✓ Applied {len(self.config_updates)} configuration optimizations")
        return True
        
    def generate_deployment_config(self):
        """Generate optimized deployment configuration"""
        deployment_config = {
            "version": "1.0",
            "app_name": "vibestream",
            "runtime": "python3.11",
            "build_command": "pip install -r requirements.txt",
            "start_command": "gunicorn --bind 0.0.0.0:5000 --workers 4 --timeout 120 main:app",
            "environment_variables": {
                "FLASK_ENV": "production",
                "GUNICORN_WORKERS": "4",
                "GUNICORN_TIMEOUT": "120",
                "GUNICORN_KEEPALIVE": "5"
            },
            "health_check": {
                "path": "/health",
                "timeout": 30,
                "interval": 60
            }
        }
        
        with open(self.base_dir / "deployment.json", 'w') as f:
            json.dump(deployment_config, f, indent=2)
            
        print("✓ Deployment configuration generated")
        
    def run_optimization(self):
        """Run complete optimization process"""
        print("🚀 Starting VibeStream configuration optimization...")
        print("=" * 60)
        
        try:
            self.optimize_database_config()
            self.optimize_redis_config() 
            self.optimize_security_config()
            self.optimize_api_limits()
            self.optimize_monetization_config()
            self.optimize_content_config()
            
            if self.apply_optimizations():
                self.generate_deployment_config()
                print("=" * 60)
                print("🎉 Configuration optimization completed successfully!")
                print("\n📋 Next steps:")
                print("  1. Review optimized settings in .env")
                print("  2. Update API keys for external services")
                print("  3. Test application with new configuration")
                print("  4. Deploy using optimized settings")
                return True
            else:
                return False
                
        except Exception as e:
            print(f"❌ Optimization failed: {e}")
            return False

if __name__ == "__main__":
    optimizer = ConfigOptimizer()
    optimizer.run_optimization()
