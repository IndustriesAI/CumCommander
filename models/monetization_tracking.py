"""
VibeStream - Monetization Tracking Models
Models for tracking conversions, clicks, and earnings from monetization links
"""
from app import db
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON


class MonetizationClick(db.Model):
    """Tracking clicks on monetization links"""
    __tablename__ = "monetization_clicks"
    
    id = db.Column(db.Integer, primary_key=True)
    link_id = db.Column(db.Integer, db.ForeignKey("monetization_links.id"), nullable=False)
    video_id = db.Column(db.Integer, db.ForeignKey("videos.id"), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    
    session_id = db.Column(db.String(64), nullable=False)
    click_id = db.Column(db.String(64), unique=True, nullable=False)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(255), nullable=True)
    referer = db.Column(db.String(512), nullable=True)
    
    # Geolocation data
    country_code = db.Column(db.String(2), nullable=True)
    region = db.Column(db.String(100), nullable=True)
    city = db.Column(db.String(100), nullable=True)
    
    # Click data
    target_url = db.Column(db.String(1024), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    link = db.relationship("MonetizationLink", back_populates="clicks")
    video = db.relationship("Video", backref="clicks")
    user = db.relationship("User", backref="monetization_clicks")
    conversion = db.relationship("MonetizationConversion", back_populates="click", uselist=False)
    
    def __repr__(self):
        return f"<MonetizationClick {self.id} - Link {self.link_id}>"


class MonetizationConversion(db.Model):
    """Tracking conversions from monetization links"""
    __tablename__ = "monetization_conversions"
    
    id = db.Column(db.Integer, primary_key=True)
    click_id = db.Column(db.Integer, db.ForeignKey("monetization_clicks.id"), nullable=False, unique=True)
    conversion_id = db.Column(db.String(64), unique=True, nullable=False)
    
    # Conversion data
    status = db.Column(db.String(20), nullable=False, default="confirmed")  # confirmed, pending, rejected
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="USD")
    
    # Affiliate network data
    network = db.Column(db.String(50), nullable=True)
    program = db.Column(db.String(100), nullable=True)
    transaction_id = db.Column(db.String(64), nullable=True)
    
    # Additional metadata
    metadata = db.Column(JSON, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    click = db.relationship("MonetizationClick", back_populates="conversion")
    
    def __repr__(self):
        return f"<MonetizationConversion {self.id} - ${self.amount} {self.currency}>"


class MonetizationEarning(db.Model):
    """Tracking earnings from monetization links"""
    __tablename__ = "monetization_earnings"
    
    id = db.Column(db.Integer, primary_key=True)
    link_id = db.Column(db.Integer, db.ForeignKey("monetization_links.id"), nullable=False)
    
    # Timeframe
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    
    # Earnings data
    clicks = db.Column(db.Integer, default=0)
    conversions = db.Column(db.Integer, default=0)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    currency = db.Column(db.String(3), nullable=False, default="USD")
    
    # Status
    status = db.Column(db.String(20), nullable=False, default="pending")  # pending, confirmed, paid
    payment_date = db.Column(db.Date, nullable=True)
    payment_reference = db.Column(db.String(100), nullable=True)
    
    # Additional data
    notes = db.Column(db.Text, nullable=True)
    metadata = db.Column(JSON, nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    link = db.relationship("MonetizationLink", backref="earnings")
    
    def __repr__(self):
        return f"<MonetizationEarning {self.id} - ${self.amount} {self.currency}>"


class MonetizationReport(db.Model):
    """Aggregated monetization reports"""
    __tablename__ = "monetization_reports"
    
    id = db.Column(db.Integer, primary_key=True)
    
    # Report type and timeframe
    report_type = db.Column(db.String(20), nullable=False)  # daily, weekly, monthly, custom
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False)
    
    # Aggregated metrics
    total_clicks = db.Column(db.Integer, default=0)
    total_conversions = db.Column(db.Integer, default=0)
    conversion_rate = db.Column(db.Float, default=0.0)
    total_revenue = db.Column(db.Numeric(10, 2), nullable=False)
    average_order_value = db.Column(db.Numeric(10, 2), default=0)
    
    # Top performers
    top_links = db.Column(JSON, nullable=True)
    top_videos = db.Column(JSON, nullable=True)
    top_countries = db.Column(JSON, nullable=True)
    
    # Additional data
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text, nullable=True)
    
    def __repr__(self):
        return f"<MonetizationReport {self.id} - {self.report_type.capitalize()} {self.period_start} to {self.period_end}>"