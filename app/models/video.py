"""
Video and content models
"""
from datetime import datetime
from app import db

# Association table for many-to-many relationship between videos and tags
video_tags = db.Table('video_tags',
    db.Column('video_id', db.Integer, db.ForeignKey('videos.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)


class Category(db.Model):
    """Video categories"""
    __tablename__ = 'categories'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    slug = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    videos = db.relationship('Video', backref='category', lazy='dynamic')
    
    def __repr__(self):
        return f'<Category {self.name}>'


class Tag(db.Model):
    """Video tags"""
    __tablename__ = 'tags'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    slug = db.Column(db.String(50), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Tag {self.name}>'


class Video(db.Model):
    """Video content model"""
    __tablename__ = 'videos'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    original_title = db.Column(db.String(255))
    description = db.Column(db.Text)
    seo_title = db.Column(db.String(255))
    seo_description = db.Column(db.Text)
    
    # URLs and hosting
    url = db.Column(db.String(500))
    thumbnail_url = db.Column(db.String(500))
    streamtape_url = db.Column(db.String(500))
    doodstream_url = db.Column(db.String(500))
    mirrored_url = db.Column(db.String(500))
    embed_code = db.Column(db.Text)
    
    # Video metadata
    duration = db.Column(db.Integer)  # in seconds
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    dislikes = db.Column(db.Integer, default=0)
    
    # Status and classification
    is_active = db.Column(db.Boolean, default=True)
    is_featured = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)
    is_premium = db.Column(db.Boolean, default=False)
    is_exclusive = db.Column(db.Boolean, default=False)
    is_processing = db.Column(db.Boolean, default=False)
    
    # Foreign keys
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'))
    uploader_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    published_at = db.Column(db.DateTime)
    
    # External source tracking
    source = db.Column(db.String(50))  # eporner, redtube, etc.
    source_id = db.Column(db.String(100))  # original ID from source
    
    # Relationships
    tags = db.relationship('Tag', secondary=video_tags, lazy='subquery',
                          backref=db.backref('videos', lazy=True))
    
    def get_primary_url(self):
        """Get the primary streaming URL"""
        if self.mirrored_url:
            return self.mirrored_url
        elif self.streamtape_url:
            return self.streamtape_url
        elif self.doodstream_url:
            return self.doodstream_url
        return self.url
    
    def increment_views(self):
        """Increment view count"""
        self.views = (self.views or 0) + 1
        db.session.add(self)
    
    def get_price_tier(self):
        """Get pay-per-view price tier"""
        if self.is_exclusive:
            return 'exclusive'  # $9.99
        elif self.is_premium:
            return 'premium'    # $4.99
        else:
            return 'standard'   # $2.99
    
    def to_dict(self):
        """Convert to dictionary for API responses"""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'thumbnail_url': self.thumbnail_url,
            'duration': self.duration,
            'views': self.views,
            'is_premium': self.is_premium,
            'is_exclusive': self.is_exclusive,
            'category': self.category.name if self.category else None,
            'tags': [tag.name for tag in self.tags],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Video {self.title}>'