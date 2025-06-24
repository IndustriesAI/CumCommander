"""
Monetization routes - moved from root monetization.py
"""
import os
import stripe
from datetime import datetime, timedelta
from flask import request, redirect, url_for, flash, render_template, jsonify, session
from flask_login import login_required, current_user
import logging

from app.monetization import bp
from app.models import Video, db

# Initialize Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# Get domain for redirects
DOMAIN = os.environ.get('REPLIT_DEV_DOMAIN') if os.environ.get('REPLIT_DEPLOYMENT') else os.environ.get('REPLIT_DOMAINS', 'localhost:5000').split(',')[0]
if DOMAIN and not DOMAIN.startswith('http'):
    DOMAIN = f'https://{DOMAIN}'

logger = logging.getLogger(__name__)

# Subscription Plans
SUBSCRIPTION_PLANS = {
    'premium_monthly': {
        'name': 'Premium Monthly',
        'price': 1999,  # $19.99 in cents
        'currency': 'usd',
        'interval': 'month',
        'description': 'Unlimited access to premium videos, HD streaming, and exclusive content'
    },
    'premium_yearly': {
        'name': 'Premium Yearly',
        'price': 19999,  # $199.99 in cents (save $40)
        'currency': 'usd',
        'interval': 'year',
        'description': 'Annual premium subscription - save $40! Unlimited access to all premium content'
    },
    'vip_monthly': {
        'name': 'VIP Monthly',
        'price': 4999,  # $49.99 in cents
        'currency': 'usd',
        'interval': 'month',
        'description': 'VIP access with 4K videos, early releases, and exclusive live streams'
    }
}

# Pay-per-view video prices
PPV_PRICES = {
    'standard': 299,    # $2.99
    'premium': 499,     # $4.99
    'exclusive': 999,   # $9.99
}

@bp.route('/')
def premium_home():
    """Premium subscription landing page"""
    return render_template('premium/index.html', 
                          plans=SUBSCRIPTION_PLANS,
                          current_user=current_user)

@bp.route('/subscribe/<plan_id>')
@login_required
def subscribe(plan_id):
    """Create Stripe checkout session for subscription"""
    if plan_id not in SUBSCRIPTION_PLANS:
        flash('Invalid subscription plan', 'error')
        return redirect(url_for('monetization.premium_home'))
    
    plan = SUBSCRIPTION_PLANS[plan_id]
    
    try:
        # Create Stripe checkout session
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': plan['currency'],
                    'product_data': {
                        'name': plan['name'],
                        'description': plan['description'],
                    },
                    'unit_amount': plan['price'],
                    'recurring': {
                        'interval': plan['interval'],
                    },
                },
                'quantity': 1,
            }],
            mode='subscription',
            success_url=f'{DOMAIN}/premium/success?session_id={{CHECKOUT_SESSION_ID}}',
            cancel_url=f'{DOMAIN}/premium/cancel',
            customer_email=current_user.email if hasattr(current_user, 'email') else None,
            metadata={
                'user_id': str(current_user.id),
                'plan_id': plan_id,
                'subscription_type': 'premium'
            }
        )
        
        logger.info(f"Created subscription checkout session for user {current_user.id}: {checkout_session.id}")
        return redirect(checkout_session.url, code=303)
        
    except Exception as e:
        logger.error(f"Error creating subscription checkout: {e}")
        flash(f'Payment processing error: {str(e)}', 'error')
        return redirect(url_for('monetization.premium_home'))

@bp.route('/success')
@login_required
def success():
    """Handle successful subscription payment"""
    session_id = request.args.get('session_id')
    
    if not session_id:
        flash('Invalid payment session', 'error')
        return redirect(url_for('monetization.premium_home'))
    
    try:
        # Retrieve the checkout session
        checkout_session = stripe.checkout.Session.retrieve(session_id)
        
        if checkout_session.payment_status == 'paid':
            # Update user subscription status
            subscription_id = checkout_session.subscription
            plan_id = checkout_session.metadata.get('plan_id')
            
            # Store subscription details in session for now
            session['subscription_id'] = subscription_id
            session['plan_id'] = plan_id
            session['subscription_active'] = True
            session['subscription_start'] = datetime.utcnow().isoformat()
            
            flash('Welcome to Cum Commander Premium! Your subscription is now active.', 'success')
            logger.info(f"User {current_user.id} successfully subscribed to {plan_id}")
            
            return render_template('premium/success.html', 
                                  plan=SUBSCRIPTION_PLANS.get(plan_id, {}),
                                  checkout_session=checkout_session)
        else:
            flash('Payment was not completed successfully', 'error')
            return redirect(url_for('monetization.premium_home'))
            
    except Exception as e:
        logger.error(f"Error processing successful payment: {e}")
        flash(f'Error verifying payment: {str(e)}', 'error')
        return redirect(url_for('monetization.premium_home'))

@bp.route('/cancel')
def cancel():
    """Handle cancelled payment"""
    flash('Payment was cancelled. You can try again anytime.', 'info')
    return render_template('premium/cancel.html')

@bp.route('/manage')
@login_required
def manage_subscription():
    """Manage subscription page"""
    subscription_id = session.get('subscription_id')
    plan_id = session.get('plan_id')
    
    subscription_info = None
    if subscription_id:
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            subscription_info = {
                'id': subscription.id,
                'status': subscription.status,
                'current_period_end': datetime.fromtimestamp(subscription.current_period_end),
                'plan': SUBSCRIPTION_PLANS.get(plan_id, {}),
                'cancel_at_period_end': subscription.cancel_at_period_end
            }
        except Exception as e:
            logger.error(f"Error retrieving subscription: {e}")
    
    return render_template('premium/manage.html', 
                          subscription=subscription_info,
                          ppv_videos=session.get('ppv_videos', []))

@bp.route('/pay-per-view/<int:video_id>')
@login_required
def pay_per_view(video_id):
    """Create Stripe checkout session for pay-per-view video"""
    video = Video.query.get_or_404(video_id)
    
    # Determine price based on video type
    if hasattr(video, 'is_exclusive') and video.is_exclusive:
        price_key = 'exclusive'
    elif video.is_premium:
        price_key = 'premium'
    else:
        price_key = 'standard'
    
    price = PPV_PRICES[price_key]
    
    try:
        # Create Stripe checkout session
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': f'Video: {video.title}',
                        'description': video.description or 'Premium video access',
                    },
                    'unit_amount': price,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=f'{DOMAIN}/premium/ppv-success?session_id={{CHECKOUT_SESSION_ID}}&video_id={video_id}',
            cancel_url=f'{DOMAIN}/video/{video_id}',
            customer_email=current_user.email if hasattr(current_user, 'email') else None,
            metadata={
                'user_id': str(current_user.id),
                'video_id': str(video_id),
                'payment_type': 'pay_per_view'
            }
        )
        
        logger.info(f"Created PPV checkout session for user {current_user.id}, video {video_id}: {checkout_session.id}")
        return redirect(checkout_session.url, code=303)
        
    except Exception as e:
        logger.error(f"Error creating PPV checkout: {e}")
        flash(f'Payment processing error: {str(e)}', 'error')
        return redirect(url_for('main.video_detail', video_id=video_id))


def has_premium_access(user_id=None):
    """Check if user has premium access"""
    if not user_id and current_user.is_authenticated:
        user_id = current_user.id
    
    # Check session for subscription status
    return session.get('subscription_active', False)


def has_video_access(video_id, user_id=None):
    """Check if user has access to specific video"""
    if not user_id and current_user.is_authenticated:
        user_id = current_user.id
    
    # Check if user has premium subscription
    if has_premium_access(user_id):
        return True
    
    # Check if user purchased this specific video
    ppv_videos = session.get('ppv_videos', [])
    return video_id in ppv_videos