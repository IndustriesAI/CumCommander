#!/bin/bash

# Run the ultra-lightweight EPorner test app
gunicorn --bind 0.0.0.0:5000 --reuse-port --reload eporner_test_app:app