"""
VibeStream - Form Classes
"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, URL, Optional, NumberRange
from models import Category

class CategoryForm(FlaskForm):
    """Category creation/edit form"""
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=64)])
    slug = StringField('Slug', validators=[DataRequired(), Length(min=2, max=64)])
    description = TextAreaField('Description', validators=[Optional(), Length(max=500)])
    is_active = BooleanField('Active')
    submit = SubmitField('Save')

class VideoEditForm(FlaskForm):
    """Video edit form"""
    title = StringField('Title', validators=[DataRequired(), Length(min=3, max=256)])
    category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
    is_active = BooleanField('Active')
    is_featured = BooleanField('Featured')
    is_trending = BooleanField('Trending')
    seo_title = StringField('SEO Title', validators=[Optional(), Length(max=256)])
    seo_description = TextAreaField('SEO Description', validators=[Optional(), Length(max=1000)])
    submit = SubmitField('Save')
    
    def __init__(self, *args, **kwargs):
        super(VideoEditForm, self).__init__(*args, **kwargs)
        # Populate category choices
        self.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name).all()]

class SettingsForm(FlaskForm):
    """Settings form"""
    site_name = StringField('Site Name', validators=[DataRequired(), Length(max=64)])
    site_description = TextAreaField('Site Description', validators=[DataRequired(), Length(max=500)])
    videos_per_page = IntegerField('Videos Per Page', validators=[DataRequired(), NumberRange(min=1, max=100)])
    trending_threshold = IntegerField('Trending Threshold', validators=[DataRequired(), NumberRange(min=1)])
    fetch_interval_hours = IntegerField('Fetch Interval (Hours)', validators=[DataRequired(), NumberRange(min=1, max=72)])
    submit = SubmitField('Save')

class MonetizationLinkForm(FlaskForm):
    """Monetization link form"""
    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=64)])
    base_url = StringField('Base URL', validators=[DataRequired(), Length(min=5, max=512), URL()])
    affiliate_id = StringField('Affiliate ID', validators=[Optional(), Length(max=128)])
    utm_source = StringField('UTM Source', validators=[Optional(), Length(max=64)])
    utm_medium = StringField('UTM Medium', validators=[Optional(), Length(max=64)])
    utm_campaign = StringField('UTM Campaign', validators=[Optional(), Length(max=64)])
    is_active = BooleanField('Active')
    submit = SubmitField('Save')
    
    def get_tracking_params(self):
        """Get tracking parameters as a dict"""
        params = {}
        if self.utm_source.data:
            params['utm_source'] = self.utm_source.data
        if self.utm_medium.data:
            params['utm_medium'] = self.utm_medium.data
        if self.utm_campaign.data:
            params['utm_campaign'] = self.utm_campaign.data
        return params

class GeoTargetingForm(FlaskForm):
    """Geo targeting form"""
    country_code = StringField('Country Code', validators=[DataRequired(), Length(min=2, max=2)])
    link_id = SelectField('Monetization Link', coerce=int, validators=[DataRequired()])
    priority = IntegerField('Priority', validators=[DataRequired(), NumberRange(min=0, max=100)])
    is_active = BooleanField('Active')
    submit = SubmitField('Save')
    
    def __init__(self, *args, **kwargs):
        from models import MonetizationLink
        super(GeoTargetingForm, self).__init__(*args, **kwargs)
        # Populate link choices
        self.link_id.choices = [(l.id, l.name) for l in MonetizationLink.query.filter_by(is_active=True).all()]

class VideoMonetizationForm(FlaskForm):
    """Video monetization form"""
    monetization_type = SelectField('Monetization Type', choices=[
        ('default', 'Default'), 
        ('ads', 'Ads Only'), 
        ('links', 'Links Only'), 
        ('both', 'Ads and Links'), 
        ('none', 'No Monetization')
    ])
    ad_frequency = IntegerField('Ad Frequency (seconds)', validators=[NumberRange(min=15, max=300)])
    primary_link_id = SelectField('Primary Link', coerce=int, validators=[Optional()])
    secondary_link_id = SelectField('Secondary Link', coerce=int, validators=[Optional()])
    is_active = BooleanField('Active')
    submit = SubmitField('Save')
    
    def __init__(self, *args, **kwargs):
        from models import MonetizationLink
        super(VideoMonetizationForm, self).__init__(*args, **kwargs)
        # Populate link choices
        links = MonetizationLink.query.filter_by(is_active=True).all()
        self.primary_link_id.choices = [(0, 'None')] + [(l.id, l.name) for l in links]
        self.secondary_link_id.choices = [(0, 'None')] + [(l.id, l.name) for l in links]