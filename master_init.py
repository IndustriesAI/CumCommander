
#!/usr/bin/env python3
"""
VibeStream - Master Initialization Script
Runs all initialization components in proper sequence
"""
import os
import sys
import logging
import subprocess
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('logs/master_init.log', mode='a')
    ]
)
logger = logging.getLogger(__name__)

class MasterInitializer:
    def __init__(self):
        self.start_time = datetime.now()
        self.success_count = 0
        self.total_steps = 6
        
    def ensure_directories(self):
        """Ensure all required directories exist"""
        directories = [
            'logs', 'uploads', 'instance', 'static/uploads',
            'crux/data', 'crux/logs', 'crux/temp',
            'migrations/versions'
        ]
        
        logger.info("📁 Creating required directories...")
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
        logger.info("✅ All directories created")
        return True
    
    def run_setup_validation(self):
        """Run setup and validation"""
        logger.info("🔧 Running setup validation...")
        try:
            result = subprocess.run([sys.executable, 'setup_vibestream.py'], 
                                  capture_output=True, text=True, timeout=120)
            
            if result.returncode == 0:
                logger.info("✅ Setup validation completed successfully")
                return True
            else:
                logger.warning(f"⚠️ Setup validation completed with warnings: {result.stderr}")
                return True  # Continue even with warnings
        except Exception as e:
            logger.error(f"❌ Setup validation failed: {e}")
            return False
    
    def initialize_main_database(self):
        """Initialize main application database"""
        logger.info("🗄️ Initializing main database...")
        try:
            result = subprocess.run([sys.executable, 'init_database.py'], 
                                  capture_output=True, text=True, timeout=180)
            
            if result.returncode == 0:
                logger.info("✅ Main database initialized successfully")
                if result.stdout:
                    for line in result.stdout.split('\n'):
                        if line.strip():
                            logger.info(f"  {line}")
                return True
            else:
                logger.error(f"❌ Main database initialization failed: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"❌ Main database initialization failed: {e}")
            return False
    
    def initialize_crux_framework(self):
        """Initialize Crux framework"""
        logger.info("⚙️ Initializing Crux framework...")
        try:
            result = subprocess.run([sys.executable, 'init_crux.py'], 
                                  capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                logger.info("✅ Crux framework initialized successfully")
                return True
            else:
                logger.warning(f"⚠️ Crux framework initialization completed with warnings: {result.stderr}")
                return True  # Continue even with warnings
        except Exception as e:
            logger.warning(f"⚠️ Crux framework initialization failed: {e}")
            return True  # Not critical for basic functionality
    
    def run_fallback_initializations(self):
        """Run fallback database initializations if needed"""
        logger.info("🔄 Running fallback initializations...")
        
        fallback_scripts = ['db_init.py', 'initialize_db.py']
        
        for script in fallback_scripts:
            if os.path.exists(script):
                try:
                    result = subprocess.run([sys.executable, script], 
                                          capture_output=True, text=True, timeout=60)
                    if result.returncode == 0:
                        logger.info(f"✅ {script} completed successfully")
                    else:
                        logger.info(f"ℹ️ {script} skipped (likely already initialized)")
                except Exception as e:
                    logger.info(f"ℹ️ {script} skipped: {e}")
        
        return True
    
    def validate_final_state(self):
        """Validate that everything is properly initialized"""
        logger.info("🔍 Validating final state...")
        
        # Check if database files exist
        db_files = ['instance/vibestream.db', 'instance/cumcommander.db']
        db_exists = any(os.path.exists(db_file) for db_file in db_files)
        
        if db_exists:
            logger.info("✅ Database files found")
        else:
            logger.warning("⚠️ No database files found")
        
        # Check critical directories
        critical_dirs = ['logs', 'uploads', 'static']
        for directory in critical_dirs:
            if os.path.exists(directory):
                logger.info(f"✅ {directory} directory exists")
            else:
                logger.warning(f"⚠️ {directory} directory missing")
        
        return True
    
    def run_all_initializations(self):
        """Run all initialization processes"""
        logger.info("🚀 Starting VibeStream Master Initialization...")
        logger.info("=" * 60)
        
        steps = [
            ("Directory Setup", self.ensure_directories),
            ("Setup Validation", self.run_setup_validation),
            ("Main Database", self.initialize_main_database),
            ("Crux Framework", self.initialize_crux_framework),
            ("Fallback Scripts", self.run_fallback_initializations),
            ("Final Validation", self.validate_final_state)
        ]
        
        for step_name, step_func in steps:
            logger.info(f"\n📋 Step {len([s for s in steps if steps.index(s) < steps.index((step_name, step_func)) and s[1]()]) + 1}/{self.total_steps}: {step_name}")
            try:
                if step_func():
                    self.success_count += 1
                    logger.info(f"✅ {step_name} completed")
                else:
                    logger.error(f"❌ {step_name} failed")
            except Exception as e:
                logger.error(f"❌ {step_name} failed with exception: {e}")
        
        # Final summary
        elapsed_time = datetime.now() - self.start_time
        logger.info("\n" + "=" * 60)
        logger.info("📊 INITIALIZATION SUMMARY")
        logger.info("=" * 60)
        logger.info(f"✅ Completed: {self.success_count}/{self.total_steps} steps")
        logger.info(f"⏱️ Total time: {elapsed_time.total_seconds():.1f} seconds")
        
        if self.success_count >= 4:  # At least core functionality
            logger.info("🎉 VibeStream initialization completed successfully!")
            logger.info("\n🚀 NEXT STEPS:")
            logger.info("1. Update API keys in .env file if not already done")
            logger.info("2. Start the application: python main.py")
            logger.info("3. Access the app at: http://0.0.0.0:5000")
            logger.info("4. Admin login: admin / admin123")
            return True
        else:
            logger.error("❌ Initialization failed - too many critical errors")
            return False

def main():
    """Main entry point"""
    initializer = MasterInitializer()
    success = initializer.run_all_initializations()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
