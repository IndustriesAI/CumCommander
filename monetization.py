"""
Cum Commander - Stripe Monetization System
This module handles premium subscriptions, pay-per-view videos, and payment processing
"""
import os
import stripe
from datetime import datetime, timedelta
from flask import Blueprint, request, redirect, url_for, flash, render_template, jsonify, session
from flask_login import login_required, current_user
import logging

# Initialize Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY')

# Get domain for redirects
DOMAIN = os.environ.get('REPLIT_DEV_DOMAIN') if os.environ.get('REPLIT_DEPLOYMENT') else os.environ.get('REPLIT_DOMAINS', 'localhost:5000').split(',')[0]
if not DOMAIN.startswith('http'):
    DOMAIN = f'https://{DOMAIN}'

logger = logging.getLogger(__name__)

# Create Blueprint
monetization_bp = Blueprint('monetization', __name__, url_prefix='/premium')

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

@monetization_bp.route('/')
def premium_home():
    """Premium subscription landing page"""
    return render_template('premium/index.html', 
                          plans=SUBSCRIPTION_PLANS,
                          current_user=current_user)

@monetization_bp.route('/subscribe/<plan_id>')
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
                        'images': [f'{DOMAIN}/static/img/premium-logo.png'],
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
                'user_id': current_user.id,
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

@monetization_bp.route('/pay-per-view/<int:video_id>')
@login_required
def pay_per_view(video_id):
    """Create Stripe checkout session for pay-per-view video"""
    from models import Video
    
    video = Video.query.get_or_404(video_id)
    
    # Determine price based on video type
    if video.is_exclusive:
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
                        'images': [video.thumbnail_url] if video.thumbnail_url else [],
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
                'user_id': current_user.id,
                'video_id': video_id,
                'payment_type': 'pay_per_view'
            }
        )
        
        logger.info(f"Created PPV checkout session for user {current_user.id}, video {video_id}: {checkout_session.id}")
        return redirect(checkout_session.url, code=303)
        
    except Exception as e:
        logger.error(f"Error creating PPV checkout: {e}")
        flash(f'Payment processing error: {str(e)}', 'error')
        return redirect(url_for('video_detail', video_id=video_id))

@monetization_bp.route('/success')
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
            # In production, you'd save this to the database
            session['subscription_id'] = subscription_id
            session['plan_id'] = plan_id
            session['subscription_active'] = True
            session['subscription_start'] = datetime.utcnow().isoformat()
            
            flash('Welcome to Cum Commander Premium! Your subscription is now active.', 'success')
            logger.info(f"User {current_user.id} successfully subscribed to {plan_id}")
            
            return render_template('premium/success.html', 
                                  plan=SUBSCRIPTION_PLANS.get(plan_id, {}),
                                  session=checkout_session)
        else:
            flash('Payment was not completed successfully', 'error')
            return redirect(url_for('monetization.premium_home'))
            
    except Exception as e:
        logger.error(f"Error processing successful payment: {e}")
        flash(f'Error verifying payment: {str(e)}', 'error')
        return redirect(url_for('monetization.premium_home'))

@monetization_bp.route('/ppv-success')
@login_required
def ppv_success():
    """Handle successful pay-per-view payment"""
    session_id = request.args.get('session_id')
    video_id = request.args.get('video_id')
    
    if not session_id or not video_id:
        flash('Invalid payment session', 'error')
        return redirect(url_for('index'))
    
    try:
        # Retrieve the checkout session
        checkout_session = stripe.checkout.Session.retrieve(session_id)
        
        if checkout_session.payment_status == 'paid':
            # Grant access to the video
            # Store in session for now - in production, save to database
            ppv_videos = session.get('ppv_videos', [])
            if int(video_id) not in ppv_videos:
                ppv_videos.append(int(video_id))
                session['ppv_videos'] = ppv_videos
            
            flash('Payment successful! You now have access to this premium video.', 'success')
            logger.info(f"User {current_user.id} purchased PPV access to video {video_id}")
            
            return redirect(url_for('video_detail', video_id=video_id))
        else:
            flash('Payment was not completed successfully', 'error')
            return redirect(url_for('video_detail', video_id=video_id))
            
    except Exception as e:
        logger.error(f"Error processing PPV payment: {e}")
        flash(f'Error verifying payment: {str(e)}', 'error')
        return redirect(url_for('video_detail', video_id=video_id))

@monetization_bp.route('/cancel')
def cancel():
    """Handle cancelled payment"""
    flash('Payment was cancelled. You can try again anytime.', 'info')
    return render_template('premium/cancel.html')

@monetization_bp.route('/manage')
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

@monetization_bp.route('/cancel-subscription', methods=['POST'])
@login_required
def cancel_subscription():
    """Cancel user subscription"""
    subscription_id = session.get('subscription_id')
    
    if not subscription_id:
        flash('No active subscription found', 'error')
        return redirect(url_for('monetization.manage_subscription'))
    
    try:
        # Cancel the subscription at the end of the current period
        subscription = stripe.Subscription.modify(
            subscription_id,
            cancel_at_period_end=True
        )
        
        flash('Your subscription will be cancelled at the end of the current billing period.', 'info')
        logger.info(f"User {current_user.id} cancelled subscription {subscription_id}")
        
    except Exception as e:
        logger.error(f"Error cancelling subscription: {e}")
        flash(f'Error cancelling subscription: {str(e)}', 'error')
    
    return redirect(url_for('monetization.manage_subscription'))

@monetization_bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhooks"""
    payload = request.get_data(as_text=True)
    sig_header = request.headers.get('Stripe-Signature')
    
    # Webhook endpoint secret (set this in your Stripe dashboard)
    endpoint_secret = os.environ.get('STRIPE_WEBHOOK_SECRET')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        logger.error("Invalid payload in webhook")
        return 'Invalid payload', 400
    except stripe.error.SignatureVerificationError:
        logger.error("Invalid signature in webhook")
        return 'Invalid signature', 400
    
    # Handle the event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        logger.info(f"Checkout session completed: {session['id']}")
        
        # Handle successful payment
        # In production, update database records here
        
    elif event['type'] == 'invoice.payment_succeeded':
        invoice = event['data']['object']
        logger.info(f"Invoice payment succeeded: {invoice['id']}")
        
        # Handle successful recurring payment
        
    elif event['type'] == 'customer.subscription.deleted':
        subscription = event['data']['object']
        logger.info(f"Subscription cancelled: {subscription['id']}")
        
        # Handle subscription cancellation
        
    else:
        logger.info(f"Unhandled event type: {event['type']}")
    
    return jsonify(success=True)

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

def get_subscription_status(user_id=None):
    """Get user's subscription status"""
    if not user_id and current_user.is_authenticated:
        user_id = current_user.id
    
    return {
        'has_premium': has_premium_access(user_id),
        'subscription_id': session.get('subscription_id'),
        'plan_id': session.get('plan_id'),
        'ppv_videos': session.get('ppv_videos', [])
    }