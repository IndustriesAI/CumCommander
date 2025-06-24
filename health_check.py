#!/usr/bin/env python
"""
Health check endpoint for Cum Commander
Used by Docker healthcheck and load balancers
"""
import os
import sys
import json
from datetime import datetime
from flask import Flask, jsonify, request

def create_health_app():
    """Create minimal Flask app for health checks"""
    app = Flask(__name__)
    
    @app.route('/health')
    def health_check():
        """Comprehensive health check endpoint"""
        health_status = {
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'version': '1.0.0',
            'environment': os.environ.get('FLASK_ENV', 'unknown'),
            'checks': {}
        }
        
        overall_status = True
        
        # Database check
        try:
            from app.models import db
            db.engine.execute('SELECT 1')
            health_status['checks']['database'] = 'healthy'
        except Exception as e:
            health_status['checks']['database'] = f'unhealthy: {str(e)}'
            overall_status = False
        
        # Redis check
        try:
            import redis
            r = redis.from_url(os.environ.get('REDIS_URL', 'redis://localhost:6379/0'))
            r.ping()
            health_status['checks']['redis'] = 'healthy'
        except Exception as e:
            health_status['checks']['redis'] = f'unhealthy: {str(e)}'
            overall_status = False
        
        # Celery check
        try:
            from app.tasks.celery import make_celery
            celery = make_celery()
            # Check if workers are responding
            inspect = celery.control.inspect()
            stats = inspect.stats()
            if stats:
                health_status['checks']['celery'] = 'healthy'
                health_status['workers'] = len(stats)
            else:
                health_status['checks']['celery'] = 'no workers available'
                overall_status = False
        except Exception as e:
            health_status['checks']['celery'] = f'unhealthy: {str(e)}'
            overall_status = False
        
        # API Keys check
        api_keys = {
            'stripe': os.environ.get('STRIPE_SECRET_KEY'),
            'openrouter': os.environ.get('OPENROUTER_API_KEY'),
            'streamtape': os.environ.get('STREAMTAPE_KEY'),
            'doodstream': os.environ.get('DOODSTREAM_API_KEY'),
            'mirrored': os.environ.get('MIRRORED_API_KEY')
        }
        
        health_status['api_keys'] = {
            key: 'configured' if value else 'missing'
            for key, value in api_keys.items()
        }
        
        # Set overall status
        health_status['status'] = 'healthy' if overall_status else 'unhealthy'
        status_code = 200 if overall_status else 503
        
        return jsonify(health_status), status_code
    
    @app.route('/ready')
    def readiness_check():
        """Kubernetes readiness probe"""
        try:
            from app.models import db
            db.engine.execute('SELECT 1')
            return jsonify({'status': 'ready'}), 200
        except Exception:
            return jsonify({'status': 'not ready'}), 503
    
    @app.route('/live')
    def liveness_check():
        """Kubernetes liveness probe"""
        return jsonify({
            'status': 'alive',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    
    @app.route('/metrics')
    def metrics():
        """Basic metrics endpoint"""
        try:
            from app.models import Video, User, Subscription
            
            metrics = {
                'videos_total': Video.query.count(),
                'videos_active': Video.query.filter_by(is_active=True).count(),
                'videos_premium': Video.query.filter_by(is_premium=True).count(),
                'users_total': User.query.count(),
                'subscriptions_active': Subscription.query.filter_by(status='active').count(),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            return jsonify(metrics), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return app

if __name__ == '__main__':
    # Standalone health check script
    app = create_health_app()
    app.run(host='0.0.0.0', port=5001, debug=False)