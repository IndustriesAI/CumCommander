"""
Command line interface for Cum Commander
"""
import click
import os
from flask import current_app
from flask.cli import with_appcontext
from app.models import db, User, Category, Video, Settings
from werkzeug.security import generate_password_hash


@click.group()
def cli():
    """Cum Commander CLI commands"""
    pass


@cli.command()
@with_appcontext
def init_db():
    """Initialize the database with tables and default data"""
    click.echo('Creating database tables...')
    db.create_all()
    
    click.echo('Creating default categories...')
    create_default_categories()
    
    click.echo('Creating admin user...')
    create_admin_user()
    
    click.echo('Setting default configuration...')
    create_default_settings()
    
    click.echo('Database initialized successfully!')


@cli.command()
@click.option('--username', prompt=True, help='Admin username')
@click.option('--email', prompt=True, help='Admin email')
@click.option('--password', prompt=True, hide_input=True, help='Admin password')
@with_appcontext
def create_admin(username, email, password):
    """Create a new admin user"""
    existing_user = User.query.filter_by(username=username).first()
    if existing_user:
        click.echo(f'User {username} already exists!')
        return
    
    user = User(
        username=username,
        email=email,
        is_admin=True
    )
    user.set_password(password)
    
    db.session.add(user)
    db.session.commit()
    
    click.echo(f'Admin user {username} created successfully!')


@cli.command()
@with_appcontext
def reset_db():
    """Reset the database (WARNING: This will delete all data!)"""
    if click.confirm('This will delete ALL data. Are you sure?'):
        click.echo('Dropping all tables...')
        db.drop_all()
        
        click.echo('Recreating tables...')
        db.create_all()
        
        click.echo('Database reset complete!')


@cli.command()
@click.option('--count', default=10, help='Number of sample videos to create')
@with_appcontext
def create_sample_data(count):
    """Create sample data for testing"""
    from datetime import datetime
    import random
    
    # Ensure categories exist
    categories = Category.query.all()
    if not categories:
        create_default_categories()
        categories = Category.query.all()
    
    click.echo(f'Creating {count} sample videos...')
    
    sample_titles = [
        'Amazing HD Video Experience',
        'Premium Quality Content',
        'Exclusive Member Content',
        'High Definition Streaming',
        'Professional Studio Production',
        'Ultra HD 4K Experience',
        'Premium Member Exclusive',
        'High Quality Adult Content',
        'Professional Video Production',
        'Exclusive Premium Access'
    ]
    
    for i in range(count):
        video = Video(
            title=f"{random.choice(sample_titles)} #{i+1}",
            description=f"Sample video description for testing purposes. Video number {i+1}.",
            thumbnail_url=f"https://via.placeholder.com/640x360?text=Video+{i+1}",
            duration=random.randint(300, 3600),  # 5 minutes to 1 hour
            views=random.randint(0, 10000),
            likes=random.randint(0, 500),
            category_id=random.choice(categories).id,
            is_active=True,
            is_featured=random.choice([True, False]),
            is_premium=random.choice([True, False]),
            created_at=datetime.utcnow(),
            published_at=datetime.utcnow()
        )
        
        db.session.add(video)
    
    db.session.commit()
    click.echo(f'Created {count} sample videos successfully!')


@cli.command()
@with_appcontext
def cleanup_processing_queue():
    """Clean up old processing queue items"""
    from datetime import datetime, timedelta
    
    cutoff_date = datetime.utcnow() - timedelta(days=7)
    
    old_items = ProcessingQueue.query.filter(
        ProcessingQueue.created_at < cutoff_date,
        ProcessingQueue.status.in_(['completed', 'failed'])
    ).all()
    
    count = len(old_items)
    
    for item in old_items:
        db.session.delete(item)
    
    db.session.commit()
    
    click.echo(f'Cleaned up {count} old processing queue items')


@cli.command()
@with_appcontext
def update_video_analytics():
    """Update video analytics and trending status"""
    from datetime import datetime, timedelta
    
    click.echo('Updating trending videos...')
    
    # Reset trending status
    Video.query.update({'is_trending': False})
    
    # Calculate trending videos (high views in last 7 days)
    recent_cutoff = datetime.utcnow() - timedelta(days=7)
    trending_videos = Video.query.filter(
        Video.is_active == True,
        Video.created_at >= recent_cutoff
    ).order_by(Video.views.desc()).limit(20).all()
    
    for video in trending_videos:
        video.is_trending = True
    
    db.session.commit()
    
    click.echo(f'Updated {len(trending_videos)} trending videos')


def create_default_categories():
    """Create default video categories"""
    default_categories = [
        {'name': 'Amateur', 'slug': 'amateur', 'description': 'Amateur and homemade content'},
        {'name': 'Professional', 'slug': 'professional', 'description': 'Professional studio content'},
        {'name': 'HD', 'slug': 'hd', 'description': 'High definition content'},
        {'name': 'Premium', 'slug': 'premium', 'description': 'Premium exclusive content'},
        {'name': 'Featured', 'slug': 'featured', 'description': 'Featured content'},
    ]
    
    for cat_data in default_categories:
        existing = Category.query.filter_by(name=cat_data['name']).first()
        if not existing:
            category = Category(**cat_data)
            db.session.add(category)
    
    db.session.commit()


def create_admin_user():
    """Create default admin user"""
    admin_username = os.environ.get('ADMIN_USERNAME', 'admin')
    admin_email = os.environ.get('ADMIN_EMAIL', 'admin@cumcommander.com')
    admin_password = os.environ.get('ADMIN_PASSWORD', 'admin123')
    
    existing_admin = User.query.filter_by(username=admin_username).first()
    if not existing_admin:
        admin = User(
            username=admin_username,
            email=admin_email,
            is_admin=True
        )
        admin.set_password(admin_password)
        db.session.add(admin)
        db.session.commit()


def create_default_settings():
    """Create default application settings"""
    default_settings = {
        'site_name': 'Cum Commander',
        'site_description': 'Premium adult video streaming platform',
        'videos_per_page': '20',
        'trending_threshold': '1000',
        'fetch_interval_hours': '24',
        'premium_monthly_price': '1999',
        'premium_yearly_price': '19999',
        'vip_monthly_price': '4999'
    }
    
    for key, value in default_settings.items():
        existing = Settings.query.filter_by(key=key).first()
        if not existing:
            setting = Settings(key=key, value=value)
            db.session.add(setting)
    
    db.session.commit()


# Register CLI commands with app
def register_cli_commands(app):
    """Register CLI commands with Flask app"""
    app.cli.add_command(cli)