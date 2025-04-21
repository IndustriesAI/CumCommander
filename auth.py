"""
VibeStream - Authentication Routes
"""
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Category
from email_validator import validate_email, EmailNotValidError
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError

# Create blueprint
auth_bp = Blueprint('auth', __name__)

# Auth forms
class LoginForm(FlaskForm):
    """Login form"""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    """Registration form"""
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8)])
    password2 = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        """Check if username is unique"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')
    
    def validate_email(self, email):
        """Check if email is unique"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different email or sign in.')

@auth_bp.context_processor
def inject_categories():
    """Inject categories for templates"""
    categories = Category.query.filter_by(is_active=True).all()
    return {'categories': categories}

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    if current_user.is_authenticated:
        return redirect(url_for('views.index'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            # Redirect to next page or home
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('views.index'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template(
        'auth/login.html',
        form=form,
        title="Sign In - VibeStream"
    )

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout route"""
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('views.index'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route (first user becomes admin)"""
    if current_user.is_authenticated:
        return redirect(url_for('views.index'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        # Check if this is the first user (make them admin)
        is_first_user = User.query.count() == 0
        
        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data,
            is_admin=is_first_user
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        if is_first_user:
            flash('You have been registered as the administrator', 'success')
        else:
            flash('Your account has been created. You can now sign in.', 'success')
        
        return redirect(url_for('auth.login'))
    
    return render_template(
        'auth/register.html',
        form=form,
        title="Register - VibeStream"
    )