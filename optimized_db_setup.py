
#!/usr/bin/env python3
"""
VibeStream - Optimized Database Setup for Replit Free Tier
Uses SQLite with performance optimizations and Replit Key-Value Store integration
"""
import os
import sqlite3
import logging
from datetime import datetime
from werkzeug.security import generate_password_hash
from replit import db as replit_db

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OptimizedReplotDatabase:
    def __init__(self):
        self.db_path = "instance/vibestream.db"
        self.ensure_instance_dir()
        
    def ensure_instance_dir(self):
        """Ensure instance directory exists"""
        os.makedirs("instance", exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        
    def optimize_sqlite(self):
        """Apply SQLite performance optimizations"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Performance optimizations for SQLite
        optimizations = [
            "PRAGMA journal_mode = WAL;",
            "PRAGMA synchronous = NORMAL;", 
            "PRAGMA cache_size = 10000;",
            "PRAGMA temp_store = MEMORY;",
            "PRAGMA mmap_size = 268435456;",  # 256MB
        ]
        
        for opt in optimizations:
            cursor.execute(opt)
            
        conn.commit()
        conn.close()
        logger.info("✅ SQLite optimizations applied")
        
    def create_tables(self):
        """Create all required tables with optimized schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP
        )
        """)
        
        # Categories table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name VARCHAR(100) NOT NULL,
            slug VARCHAR(100) UNIQUE NOT NULL,
            description TEXT,
            is_active BOOLEAN DEFAULT TRUE,
            video_count INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Videos table with optimized indexes
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title VARCHAR(255) NOT NULL,
            description TEXT,
            source_id VARCHAR(100),
            source_platform VARCHAR(50),
            embed_url VARCHAR(500),
            thumbnail_url VARCHAR(500),
            duration INTEGER,
            category_id INTEGER,
            tags TEXT,
            views INTEGER DEFAULT 0,
            likes INTEGER DEFAULT 0,
            is_active BOOLEAN DEFAULT TRUE,
            is_featured BOOLEAN DEFAULT FALSE,
            is_trending BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            processed_at TIMESTAMP,
            FOREIGN KEY (category_id) REFERENCES categories (id)
        )
        """)
        
        # Settings table for app configuration
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key VARCHAR(100) UNIQUE NOT NULL,
            value TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Create indexes for performance
        indexes = [
            "CREATE INDEX IF NOT EXISTS idx_videos_category ON videos(category_id);",
            "CREATE INDEX IF NOT EXISTS idx_videos_active ON videos(is_active);",
            "CREATE INDEX IF NOT EXISTS idx_videos_featured ON videos(is_featured);",
            "CREATE INDEX IF NOT EXISTS idx_videos_trending ON videos(is_trending);",
            "CREATE INDEX IF NOT EXISTS idx_videos_created ON videos(created_at DESC);",
            "CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);",
            "CREATE INDEX IF NOT EXISTS idx_categories_slug ON categories(slug);",
        ]
        
        for index in indexes:
            cursor.execute(index)
            
        conn.commit()
        conn.close()
        logger.info("✅ Database tables created with optimized indexes")
        
    def create_admin_user(self):
        """Create admin user"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Check if admin exists
        cursor.execute("SELECT id FROM users WHERE username = ?", ("admin",))
        if cursor.fetchone():
            logger.info("👉 Admin user already exists")
            conn.close()
            return
            
        # Create admin
        admin_password = "admin123"
        password_hash = generate_password_hash(admin_password)
        
        cursor.execute("""
        INSERT INTO users (username, email, password_hash, is_active, is_admin)
        VALUES (?, ?, ?, ?, ?)
        """, ("admin", "admin@vibestream.com", password_hash, True, True))
        
        conn.commit()
        conn.close()
        
        # Store admin info in Replit DB for easy access
        replit_db["admin_username"] = "admin"
        replit_db["admin_password"] = admin_password
        
        logger.info(f"✅ Admin user created - Username: admin, Password: {admin_password}")
        
    def create_default_categories(self):
        """Create default categories"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        categories = [
            ("Amateur", "amateur", "Real amateur content"),
            ("Asian", "asian", "Asian themed videos"),
            ("Blonde", "blonde", "Blonde performers"),
            ("Brunette", "brunette", "Brunette performers"),
            ("MILF", "milf", "Mature women content"),
            ("Teen", "teen", "Young adult content (18+)"),
            ("Lesbian", "lesbian", "Lesbian content"),
            ("Anal", "anal", "Anal content"),
        ]
        
        for name, slug, desc in categories:
            cursor.execute("""
            INSERT OR IGNORE INTO categories (name, slug, description)
            VALUES (?, ?, ?)
            """, (name, slug, desc))
            
        conn.commit()
        conn.close()
        logger.info("✅ Default categories created")
        
    def create_sample_videos(self):
        """Create sample videos for testing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get amateur category ID
        cursor.execute("SELECT id FROM categories WHERE slug = ?", ("amateur",))
        cat_result = cursor.fetchone()
        if not cat_result:
            conn.close()
            return
            
        category_id = cat_result[0]
        
        sample_videos = [
            ("Sample Amateur Video 1", "Hot amateur couple", "sample_001", "streamtape", 1245),
            ("Sample Amateur Video 2", "Real homemade content", "sample_002", "streamtape", 1560),
            ("Sample Amateur Video 3", "Couple intimate moments", "sample_003", "streamtape", 980),
        ]
        
        for title, desc, source_id, platform, duration in sample_videos:
            cursor.execute("""
            INSERT OR IGNORE INTO videos 
            (title, description, source_id, source_platform, duration, category_id, views, likes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (title, desc, source_id, platform, duration, category_id, 
                  random.randint(100, 5000), random.randint(10, 500)))
            
        conn.commit()
        conn.close()
        logger.info("✅ Sample videos created")
        
    def setup_replit_integration(self):
        """Set up Replit Key-Value Store integration"""
        try:
            # Store app metadata in Replit DB
            replit_db["app_name"] = "VibeStream"
            replit_db["app_version"] = "1.0.0"
            replit_db["setup_date"] = datetime.now().isoformat()
            replit_db["database_type"] = "sqlite"
            replit_db["database_optimized"] = True
            
            # Store critical settings
            replit_db["videos_per_page"] = 20
            replit_db["trending_threshold"] = 1000
            
            logger.info("✅ Replit Key-Value Store integration setup")
        except Exception as e:
            logger.warning(f"⚠️ Replit DB not available: {e}")
            
    def run_setup(self):
        """Run complete database setup"""
        logger.info("🚀 Starting optimized VibeStream database setup...")
        
        self.optimize_sqlite()
        self.create_tables()
        self.create_admin_user()
        self.create_default_categories()
        self.create_sample_videos()
        self.setup_replit_integration()
        
        logger.info("🎉 Database setup completed successfully!")
        logger.info("📊 Next steps:")
        logger.info("  1. Run the app: python3 main.py")
        logger.info("  2. Access admin: http://0.0.0.0:5000/admin")
        logger.info("  3. Login with: admin / admin123")

if __name__ == "__main__":
    import random
    setup = OptimizedReplotDatabase()
    setup.run_setup()
