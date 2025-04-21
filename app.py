"""
VibeStream - Simple Flask Application
This file is used for demonstration purposes
"""
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        "status": "ok",
        "message": "VibeStream API is running"
    })

@app.route('/api/categories')
def categories():
    return jsonify({
        "status": "ok",
        "data": [
            {"id": 1, "name": "Amateur", "slug": "amateur"},
            {"id": 2, "name": "Asian", "slug": "asian"},
            {"id": 3, "name": "Blonde", "slug": "blonde"},
            {"id": 4, "name": "Brunette", "slug": "brunette"}
        ]
    })

@app.route('/api/videos')
def videos():
    return jsonify({
        "status": "ok",
        "data": {
            "items": [
                {
                    "id": 1,
                    "title": "Sample Video 1",
                    "duration": 180,
                    "thumbnail_url": "https://example.com/thumb1.jpg",
                    "views": 1250,
                    "likes": 85
                },
                {
                    "id": 2,
                    "title": "Sample Video 2",
                    "duration": 240,
                    "thumbnail_url": "https://example.com/thumb2.jpg",
                    "views": 980,
                    "likes": 65
                }
            ],
            "total": 2,
            "page": 1,
            "per_page": 10,
            "total_pages": 1
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)