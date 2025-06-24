-- Database initialization script for Cum Commander
-- This file is executed when PostgreSQL container starts

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_videos_active ON videos(is_active) WHERE is_active = true;
CREATE INDEX IF NOT EXISTS idx_videos_premium ON videos(is_premium) WHERE is_premium = true;
CREATE INDEX IF NOT EXISTS idx_videos_featured ON videos(is_featured) WHERE is_featured = true;
CREATE INDEX IF NOT EXISTS idx_videos_trending ON videos(is_trending) WHERE is_trending = true;
CREATE INDEX IF NOT EXISTS idx_videos_category ON videos(category_id);
CREATE INDEX IF NOT EXISTS idx_videos_created ON videos(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_videos_views ON videos(views DESC);
CREATE INDEX IF NOT EXISTS idx_videos_source ON videos(source, source_id);

-- Full text search indexes
CREATE INDEX IF NOT EXISTS idx_videos_title_search ON videos USING gin(to_tsvector('english', title));
CREATE INDEX IF NOT EXISTS idx_videos_description_search ON videos USING gin(to_tsvector('english', description));

-- User indexes
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_admin ON users(is_admin) WHERE is_admin = true;

-- Subscription indexes
CREATE INDEX IF NOT EXISTS idx_subscriptions_user ON subscriptions(user_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_stripe ON subscriptions(stripe_subscription_id);
CREATE INDEX IF NOT EXISTS idx_subscriptions_active ON subscriptions(status) WHERE status = 'active';

-- Payment indexes
CREATE INDEX IF NOT EXISTS idx_payments_user ON payments(user_id);
CREATE INDEX IF NOT EXISTS idx_payments_video ON payments(video_id);
CREATE INDEX IF NOT EXISTS idx_payments_status ON payments(status);
CREATE INDEX IF NOT EXISTS idx_payments_created ON payments(created_at DESC);

-- Processing queue indexes
CREATE INDEX IF NOT EXISTS idx_queue_status ON processing_queue(status);
CREATE INDEX IF NOT EXISTS idx_queue_created ON processing_queue(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_queue_task_id ON processing_queue(task_id);

-- Insert default admin user (password: admin123)
INSERT INTO users (username, email, password_hash, is_admin, created_at) 
VALUES ('admin', 'admin@cumcommander.com', 'scrypt:32768:8:1$yWCo8qAEAg3EL0J5$e8f4b7a8e8d8c8b8a8f8e8d8c8b8a8f8e8d8c8b8a8f8e8d8c8b8a8f8e8d8c8b8a8f8e8d8c8b8a8f8e8d8c8b8a8f8e8d8', true, NOW())
ON CONFLICT (username) DO NOTHING;

-- Insert default categories
INSERT INTO categories (name, slug, description, created_at) VALUES
('Amateur', 'amateur', 'Amateur and homemade content', NOW()),
('Professional', 'professional', 'Professional studio content', NOW()),
('Fetish', 'fetish', 'Fetish and BDSM content', NOW()),
('Vintage', 'vintage', 'Classic and vintage content', NOW()),
('HD', 'hd', 'High definition premium content', NOW())
ON CONFLICT (name) DO NOTHING;

-- Insert default settings
INSERT INTO settings (key, value, description, created_at) VALUES
('site_name', 'Cum Commander', 'Site name displayed in header', NOW()),
('site_description', 'Premium adult video streaming platform', 'Site description for SEO', NOW()),
('videos_per_page', '20', 'Number of videos to display per page', NOW()),
('trending_threshold', '1000', 'Minimum views to be considered trending', NOW()),
('fetch_interval_hours', '24', 'Hours between automatic video fetching', NOW()),
('premium_monthly_price', '1999', 'Premium monthly subscription price in cents', NOW()),
('premium_yearly_price', '19999', 'Premium yearly subscription price in cents', NOW()),
('vip_monthly_price', '4999', 'VIP monthly subscription price in cents', NOW())
ON CONFLICT (key) DO NOTHING;