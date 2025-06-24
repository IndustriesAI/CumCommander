"""
Monetization and payment processing tasks
"""
import logging
import stripe
from datetime import datetime, timedelta
from celery import current_task
from app.tasks.celery import make_celery
from app.models import db, User, Subscription, Payment
from app.config import Config

logger = logging.getLogger(__name__)
celery = make_celery()
stripe.api_key = Config.STRIPE_SECRET_KEY


@celery.task(bind=True, name='app.tasks.monetization_tasks.process_payment')
def process_payment(self, payment_id):
    """Process payment and update records"""
    try:
        payment = Payment.query.get(payment_id)
        if not payment:
            raise ValueError(f"Payment {payment_id} not found")
        
        # Verify payment with Stripe
        if payment.stripe_payment_intent_id:
            intent = stripe.PaymentIntent.retrieve(payment.stripe_payment_intent_id)
            
            if intent.status == 'succeeded':
                payment.complete_payment()
                
                # Grant access based on payment type
                if payment.payment_type == 'pay_per_view' and payment.video_id:
                    # PPV access is handled by checking payment records
                    logger.info(f"PPV access granted for user {payment.user_id}, video {payment.video_id}")
                
                # Send confirmation
                send_payment_confirmation.delay(payment_id)
                
            elif intent.status in ['failed', 'canceled']:
                payment.fail_payment()
        
        db.session.commit()
        
        logger.info(f"Processed payment {payment_id}: {payment.status}")
        return {'payment_id': payment_id, 'status': payment.status}
        
    except Exception as e:
        logger.error(f"Error processing payment {payment_id}: {str(e)}")
        
        payment = Payment.query.get(payment_id)
        if payment:
            payment.fail_payment()
            db.session.commit()
        
        raise


@celery.task(bind=True, name='app.tasks.monetization_tasks.send_payment_confirmation')
def send_payment_confirmation(self, payment_id):
    """Send payment confirmation email"""
    try:
        payment = Payment.query.get(payment_id)
        if not payment or payment.status != 'completed':
            return
        
        user = payment.user
        
        # Email content based on payment type
        if payment.payment_type == 'subscription':
            subject = "Welcome to Cum Commander Premium!"
            template = 'emails/subscription_confirmation.html'
        else:
            subject = "Video Purchase Confirmation"
            template = 'emails/ppv_confirmation.html'
        
        # Send email (implement with your email service)
        send_email(
            to=user.email,
            subject=subject,
            template=template,
            context={
                'user': user,
                'payment': payment,
                'amount': payment.get_amount_display()
            }
        )
        
        logger.info(f"Sent payment confirmation for payment {payment_id}")
        return {'payment_id': payment_id, 'email_sent': True}
        
    except Exception as e:
        logger.error(f"Error sending payment confirmation {payment_id}: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.monetization_tasks.update_subscription_status')
def update_subscription_status(self, subscription_id, stripe_event_data):
    """Update subscription status from Stripe webhook"""
    try:
        subscription = Subscription.query.filter_by(
            stripe_subscription_id=subscription_id
        ).first()
        
        if not subscription:
            logger.warning(f"Subscription {subscription_id} not found in database")
            return
        
        # Update based on Stripe event
        stripe_sub = stripe_event_data
        
        subscription.status = stripe_sub['status']
        subscription.current_period_start = datetime.fromtimestamp(
            stripe_sub['current_period_start']
        )
        subscription.current_period_end = datetime.fromtimestamp(
            stripe_sub['current_period_end']
        )
        subscription.cancel_at_period_end = stripe_sub.get('cancel_at_period_end', False)
        
        db.session.commit()
        
        # Handle specific status changes
        if stripe_sub['status'] == 'canceled':
            handle_subscription_cancellation.delay(subscription.id)
        elif stripe_sub['status'] == 'past_due':
            handle_past_due_subscription.delay(subscription.id)
        
        logger.info(f"Updated subscription {subscription_id} status to {stripe_sub['status']}")
        return {'subscription_id': subscription_id, 'status': stripe_sub['status']}
        
    except Exception as e:
        logger.error(f"Error updating subscription status {subscription_id}: {str(e)}")
        raise


@celery.task(name='app.tasks.monetization_tasks.process_subscription_renewals')
def process_subscription_renewals():
    """Process upcoming subscription renewals"""
    try:
        # Find subscriptions expiring in next 3 days
        renewal_cutoff = datetime.utcnow() + timedelta(days=3)
        
        upcoming_renewals = Subscription.query.filter(
            Subscription.status == 'active',
            Subscription.current_period_end <= renewal_cutoff,
            Subscription.cancel_at_period_end == False
        ).all()
        
        for subscription in upcoming_renewals:
            try:
                # Send renewal reminder
                send_renewal_reminder.delay(subscription.id)
                
            except Exception as e:
                logger.error(f"Error processing renewal for subscription {subscription.id}: {str(e)}")
                continue
        
        logger.info(f"Processed {len(upcoming_renewals)} upcoming renewals")
        return {'renewals_processed': len(upcoming_renewals)}
        
    except Exception as e:
        logger.error(f"Error processing subscription renewals: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.monetization_tasks.handle_subscription_cancellation')
def handle_subscription_cancellation(self, subscription_id):
    """Handle subscription cancellation"""
    try:
        subscription = Subscription.query.get(subscription_id)
        if not subscription:
            return
        
        user = subscription.user
        
        # Send cancellation confirmation
        send_email(
            to=user.email,
            subject="Subscription Cancelled",
            template='emails/subscription_cancelled.html',
            context={
                'user': user,
                'subscription': subscription,
                'access_until': subscription.current_period_end
            }
        )
        
        # Log cancellation for analytics
        logger.info(f"Handled cancellation for subscription {subscription_id}")
        
    except Exception as e:
        logger.error(f"Error handling subscription cancellation {subscription_id}: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.monetization_tasks.handle_past_due_subscription')
def handle_past_due_subscription(self, subscription_id):
    """Handle past due subscription"""
    try:
        subscription = Subscription.query.get(subscription_id)
        if not subscription:
            return
        
        user = subscription.user
        
        # Send payment reminder
        send_email(
            to=user.email,
            subject="Payment Failed - Update Payment Method",
            template='emails/payment_failed.html',
            context={
                'user': user,
                'subscription': subscription
            }
        )
        
        logger.info(f"Handled past due subscription {subscription_id}")
        
    except Exception as e:
        logger.error(f"Error handling past due subscription {subscription_id}: {str(e)}")
        raise


@celery.task(bind=True, name='app.tasks.monetization_tasks.send_renewal_reminder')
def send_renewal_reminder(self, subscription_id):
    """Send subscription renewal reminder"""
    try:
        subscription = Subscription.query.get(subscription_id)
        if not subscription:
            return
        
        user = subscription.user
        
        send_email(
            to=user.email,
            subject="Your Premium Subscription Renews Soon",
            template='emails/renewal_reminder.html',
            context={
                'user': user,
                'subscription': subscription,
                'renewal_date': subscription.current_period_end
            }
        )
        
        logger.info(f"Sent renewal reminder for subscription {subscription_id}")
        
    except Exception as e:
        logger.error(f"Error sending renewal reminder {subscription_id}: {str(e)}")
        raise


def send_email(to, subject, template, context):
    """Send email using configured email service"""
    # Implement with your preferred email service
    # For now, just log the email
    logger.info(f"Email sent to {to}: {subject}")
    pass