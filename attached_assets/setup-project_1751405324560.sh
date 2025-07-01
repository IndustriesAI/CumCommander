Python 3.13.3 (v3.13.3:6280bb54784, Apr  8 2025, 10:47:54) [Clang 15.0.0 (clang-1500.3.9.4)] on darwin
Enter "help" below or click "Help" above for more information.
#!/bin/bash
set -e # Exit immediately if a command exits with a non-zero status.

# --- Configuration ---
# Project name (can be customized if needed, but using a generic one for the script)
# Assuming "CumCommander" from previous context, adjust if different for this plan.
PROJECT_NAME="CumCommander" # Or derive from a user input if preferred
BASE_DIR="$PWD/$PROJECT_NAME" # Base directory for the project
ENV_FILE="$BASE_DIR/.env" # Environment configuration file
DOCKER_COMPOSE_FILE="$BASE_DIR/docker-compose.yml" # Docker Compose configuration

# --- Helper Functions ---
check_dependencies() {
    echo "Checking dependencies..."
    command -v docker >/dev/null 2>&1 || { echo >&2 "Docker is required but not installed. Aborting."; exit 1; }
    command -v docker-compose >/dev/null 2>&1 || { echo >&2 "Docker Compose is required but not installed. Aborting."; exit 1; }
    command -v openssl >/dev/null 2>&1 || { echo >&2 "OpenSSL is required for generating secrets but not installed. Aborting."; exit 1; }
    echo "Dependencies satisfied."
}

# Function to initialize the comprehensive project directory structure
init_project_structure() {
    echo "Initializing project structure for $PROJECT_NAME..."
    # Root directories
    mkdir -p "$BASE_DIR"/{backend,frontend,scripts,config/{nginx,celery},data/{postgres,redis},logs/{backend,nginx,celery_worker,celery_beat},tests/{unit,integration,e2e},docs/{developer,user,api}}

    # Backend structure (FastAPI)
    mkdir -p "$BASE_DIR"/backend/{app,migrations}
    mkdir -p "$BASE_DIR"/backend/app/{api,core,models,schemas,services,tasks,utils,static,templates}
    mkdir -p "$BASE_DIR"/backend/app/api/v1/endpoints
    touch "$BASE_DIR"/backend/app/__init__.py
    touch "$BASE_DIR"/backend/app/main.py
    touch "$BASE_DIR"/backend/app/core/__init__.py
    touch "$BASE_DIR"/backend/app/core/config.py
    touch "$BASE_DIR"/backend/app/core/security.py
    touch "$BASE_DIR"/backend/app/core/database.py
    touch "$BASE_DIR"/backend/app/models/__init__.py
    # Example model files based on plan
    touch "$BASE_DIR"/backend/app/models/user_models.py
    touch "$BASE_DIR"/backend/app/models/video_models.py
    touch "$BASE_DIR"/backend/app/models/monetization_models.py
    touch "$BASE_DIR"/backend/app/schemas/__init__.py
    touch "$BASE_DIR"/backend/app/schemas/user_schemas.py
    touch "$BASE_DIR"/backend/app/schemas/video_schemas.py
    touch "$BASE_DIR"/backend/app/schemas/token_schemas.py
    touch "$BASE_DIR"/backend/app/api/v1/__init__.py
    touch "$BASE_DIR"/backend/app/api/v1/api_router.py
    # Example endpoint files
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/__init__.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/auth.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/users.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/videos.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/content_management.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/monetization.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/social.py
    touch "$BASE_DIR"/backend/app/api/v1/endpoints/seo.py
    touch "$BASE_DIR"/backend/app/services/__init__.py
    # Example service files
    touch "$BASE_DIR"/backend/app/services/user_service.py
    touch "$BASE_DIR"/backend/app/services/video_processing_service.py
    touch "$BASE_DIR"/backend/app/services/streamtape_service.py
    touch "$BASE_DIR"/backend/app/services/doodstream_service.py # Added from previous context
    touch "$BASE_DIR"/backend/app/services/linkvertise_service.py
    touch "$BASE_DIR"/backend/app/services/openrouter_service.py
    touch "$BASE_DIR"/backend/app/services/notification_service.py
    touch "$BASE_DIR"/backend/app/tasks/__init__.py
    # Example task files
    touch "$BASE_DIR"/backend/app/tasks/video_tasks.py
    touch "$BASE_DIR"/backend/app/tasks/social_media_tasks.py
    touch "$BASE_DIR"/backend/app/tasks/notification_tasks.py
    touch "$BASE_DIR"/backend/app/utils/__init__.py

    # Frontend structure
    mkdir -p "$BASE_DIR"/frontend/{admin_dashboard,user_interface}
    # Admin Dashboard (React)
    mkdir -p "$BASE_DIR"/frontend/admin_dashboard/{public,src/{components,pages,services,utils,assets,hooks,contexts,layouts},tests}
    # User Interface (Vue.js)
    mkdir -p "$BASE_DIR"/frontend/user_interface/{public,src/{components,views,services,utils,assets,composables,store,layouts},tests}

    echo "Project structure initialized."
}

# Function to create the .env file with comprehensive placeholders
create_env_file() {
    echo "Creating .env file with comprehensive configuration placeholders..."
    touch "$ENV_FILE"
    cat <<EOF > "$ENV_FILE"
# --- Project Configuration ---
PROJECT_NAME=$PROJECT_NAME
ENVIRONMENT=development # development, staging, production
DEBUG=True
SECRET_KEY=$(openssl rand -hex 32)
# For FastAPI: DOMAIN can be localhost during development, or your actual domain in production.
DOMAIN=localhost

# --- Database (PostgreSQL) ---
POSTGRES_SERVER=postgres
POSTGRES_USER=admin
POSTGRES_PASSWORD=$(openssl rand -hex 16)
POSTGRES_DB=${PROJECT_NAME,,}_db
POSTGRES_PORT=5432
DATABASE_URL=postgresql://\${POSTGRES_USER}:\${POSTGRES_PASSWORD}@\${POSTGRES_SERVER}:\${POSTGRES_PORT}/\${POSTGRES_DB}

# --- Cache & Celery Broker (Redis) ---
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=$(openssl rand -hex 16)
CELERY_BROKER_URL=redis://:\${REDIS_PASSWORD}@\${REDIS_HOST}:\${REDIS_PORT}/0
CELERY_RESULT_BACKEND=redis://:\${REDIS_PASSWORD}@\${REDIS_HOST}:\${REDIS_PORT}/1

# --- Backend Application Settings ---
API_V1_STR=/api/v1
# JWT Settings for Authentication
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=7
ALGORITHM=HS256 # (e.g., HS256)
JWT_SECRET_KEY=$(openssl rand -hex 32) # For encoding/decoding JWT tokens
JWT_REFRESH_SECRET_KEY=$(openssl rand -hex 32)

# CORS Origins (comma-separated list of allowed origins)
# Example: BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:3001","https://yourdomain.com"]
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:3001","http://127.0.0.1:3000","http://127.0.0.1:3001"]

# Rate Limiting (example, adjust as needed)
DEFAULT_RATE_LIMIT=100/minute

# --- Video Processing & Storage ---
# Direct Upload Settings (e.g. max file size)
MAX_UPLOAD_SIZE_MB=1024 # 1GB
SUPPORTED_VIDEO_FORMATS=mp4,mov,avi,mkv,webm

# StreamTape API
STREAMTAPE_API_LOGIN="YOUR_STREAMTAPE_API_LOGIN"
STREAMTAPE_API_KEY="YOUR_STREAMTAPE_API_KEY"

# Doodstream API (from previous context)
DOODSTREAM_API_KEY="YOUR_DOODSTREAM_API_KEY"

# S3 Bucket Configuration (if used for direct uploads or thumbnails)
S3_ACCESS_KEY_ID="YOUR_S3_ACCESS_KEY_ID"
S3_SECRET_ACCESS_KEY="YOUR_S3_SECRET_ACCESS_KEY"
S3_BUCKET_NAME="your-s3-bucket-name-for-${PROJECT_NAME,,}"
S3_REGION="your-s3-region" # e.g., us-east-1
S3_ENDPOINT_URL="" # Optional: For S3-compatible services like MinIO

# --- Monetization ---
# Linkvertise API
LINKVERTISE_API_KEY="YOUR_LINKVERTISE_API_KEY"
LINKVERTISE_USER_ID="YOUR_LINKVERTISE_USER_ID"

# Payment Gateway (e.g., Stripe, PayPal - specific keys depend on provider)
PAYMENT_GATEWAY_PUBLISHABLE_KEY="YOUR_PG_PUBLISHABLE_KEY"
PAYMENT_GATEWAY_SECRET_KEY="YOUR_PG_SECRET_KEY"
PAYMENT_GATEWAY_WEBHOOK_SECRET="YOUR_PG_WEBHOOK_SECRET"

# --- SEO & Content Generation ---
# OpenRouter.ai API
OPENROUTER_AI_API_KEY="YOUR_OPENROUTER_AI_API_KEY"
OPENROUTER_DEFAULT_MODEL="openai/gpt-3.5-turbo" # Example model

# --- Notification System ---
# Email (e.g., Mailgun, SendGrid, SMTP)
EMAIL_PROVIDER="mailgun" # mailgun, sendgrid, smtp
MAILGUN_API_KEY="YOUR_MAILGUN_API_KEY"
MAILGUN_DOMAIN="your.mailgun.domain"
# OR for SMTP:
SMTP_HOST="your_smtp_host"
SMTP_PORT=587
SMTP_USER="your_smtp_user"
SMTP_PASSWORD="your_smtp_password"
EMAILS_FROM_EMAIL="noreply@${DOMAIN}"
EMAILS_FROM_NAME=$PROJECT_NAME

# Push Notifications (e.g., Firebase FCM - specific keys depend on provider)
# FCM_SERVER_KEY="YOUR_FCM_SERVER_KEY"

# --- Social Sharing ---
# Add API keys for each platform you integrate
# TWITTER_API_KEY="YOUR_TWITTER_API_KEY"
# TWITTER_API_SECRET_KEY="YOUR_TWITTER_API_SECRET_KEY"
# TWITTER_ACCESS_TOKEN="YOUR_TWITTER_ACCESS_TOKEN"
# TWITTER_ACCESS_TOKEN_SECRET="YOUR_TWITTER_ACCESS_TOKEN_SECRET"
# FACEBOOK_APP_ID="YOUR_FACEBOOK_APP_ID"
# FACEBOOK_APP_SECRET="YOUR_FACEBOOK_APP_SECRET"
# FACEBOOK_PAGE_ACCESS_TOKEN="YOUR_FACEBOOK_PAGE_ACCESS_TOKEN"

# --- Analytics & Error Tracking ---
# Google Analytics (Measurement ID for GA4)
GOOGLE_ANALYTICS_ID="G-XXXXXXXXXX"

# Sentry DSN for error tracking
SENTRY_DSN_BACKEND="YOUR_SENTRY_DSN_FOR_BACKEND"
SENTRY_DSN_FRONTEND_ADMIN="YOUR_SENTRY_DSN_FOR_FRONTEND_ADMIN"
SENTRY_DSN_FRONTEND_USER="YOUR_SENTRY_DSN_FOR_FRONTEND_USER"

# --- Frontend Specific ---
# These might be built into the frontend apps or passed as build args
# Admin Dashboard (React)
REACT_APP_API_BASE_URL=http://localhost:8000\${API_V1_STR}
REACT_APP_SENTRY_DSN=\${SENTRY_DSN_FRONTEND_ADMIN}
REACT_APP_GOOGLE_ANALYTICS_ID=\${GOOGLE_ANALYTICS_ID}

# User Interface (Vue.js)
VUE_APP_API_BASE_URL=http://localhost:8000\${API_V1_STR}
VUE_APP_SENTRY_DSN=\${SENTRY_DSN_FRONTEND_USER}
VUE_APP_GOOGLE_ANALYTICS_ID=\${GOOGLE_ANALYTICS_ID}

# --- CDN Configuration (Informational, actual setup is external) ---
CDN_BASE_URL="https://your-cdn-provider.com/${PROJECT_NAME,,}" # Example
EOF
    echo ".env file created successfully in $BASE_DIR."
    echo "IMPORTANT: Review and update $ENV_FILE with your actual API keys, secrets, and service configurations."
}

# Function to create the Docker Compose file
create_docker_compose_file() {
    echo "Creating Docker Compose file ($DOCKER_COMPOSE_FILE)..."
    cat <<EOF > "$DOCKER_COMPOSE_FILE"
version: '3.8'

services:
  postgres:
    image: postgres:14-alpine
    container_name: ${PROJECT_NAME,,}_postgres
    env_file: .env
    volumes:
      - ./data/postgres:/var/lib/postgresql/data
      - ./scripts/init-db.sh:/docker-entrypoint-initdb.d/init-db.sh # Optional init script
    ports:
      - "\${POSTGRES_PORT:-5432}:5432"
    networks:
      - backend_network
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U \${POSTGRES_USER} -d \${POSTGRES_DB}"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: ${PROJECT_NAME,,}_redis
    command: redis-server --requirepass \${REDIS_PASSWORD} --appendonly yes
    env_file: .env
    volumes:
      - ./data/redis:/data
    ports:
      - "\${REDIS_PORT:-6379}:6379"
    networks:
      - backend_network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "\${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: ${PROJECT_NAME,,}_backend
    env_file: .env
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload # --reload for dev
    volumes:
      - ./backend:/app
      - ./logs/backend:/app/logs
    ports:
      - "8000:8000"
    networks:
      - backend_network
      - frontend_network
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    restart: unless-stopped

  celery_worker:
    build:
      context: ./backend # Uses the same image as backend
      dockerfile: Dockerfile
    container_name: ${PROJECT_NAME,,}_celery_worker
    env_file: .env
    command: watchfiles --filter python 'celery -A app.main.celery_app worker -l info -P eventlet -Q default,video_processing,notifications,social --concurrency=4' ./app
    volumes:
      - ./backend:/app # Mount code for live reload
      - ./logs/celery_worker:/app/logs
    networks:
      - backend_network
    depends_on:
      redis:
        condition: service_healthy
      # backend: # Optional, if worker needs backend to be up for some initial setup
      #   condition: service_started
    restart: unless-stopped

  celery_beat:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: ${PROJECT_NAME,,}_celery_beat
    env_file: .env
    command: watchfiles --filter python 'celery -A app.main.celery_app beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler' ./app
    # Note: django_celery_beat.schedulers:DatabaseScheduler requires django-celery-beat and DB tables.
    # For a simpler file-based schedule, use default scheduler or celery.beat.PersistentScheduler
    # command: celery -A app.main.celery_app beat -l info
    volumes:
      - ./backend:/app
      - ./logs/celery_beat:/app/logs
    networks:
      - backend_network
    depends_on:
      redis:
        condition: service_healthy
      postgres:
        condition: service_healthy
    restart: unless-stopped

  frontend_admin: # React Admin Dashboard
    build:
      context: ./frontend/admin_dashboard
      dockerfile: Dockerfile.dev # Use Dockerfile.dev for development with hot-reloading
      args: # Pass build-time args from .env
        REACT_APP_API_BASE_URL: \${REACT_APP_API_BASE_URL}
        REACT_APP_SENTRY_DSN: \${REACT_APP_SENTRY_DSN_FRONTEND_ADMIN}
        REACT_APP_GOOGLE_ANALYTICS_ID: \${REACT_APP_GOOGLE_ANALYTICS_ID}
    container_name: ${PROJECT_NAME,,}_frontend_admin
    # env_file: .env # Not typically needed if args are used for build time and runtime is client-side
    volumes:
      - ./frontend/admin_dashboard:/app
      - /app/node_modules # Prevent host node_modules from overwriting container's
    ports:
      - "3000:3000" # Assuming React dev server runs on 3000
    networks:
      - frontend_network
    restart: unless-stopped
    # depends_on:
    #   - backend # For API calls

  frontend_user: # Vue.js User Interface
    build:
      context: ./frontend/user_interface
      dockerfile: Dockerfile.dev # Use Dockerfile.dev for development
      args:
        VUE_APP_API_BASE_URL: \${VUE_APP_API_BASE_URL}
        VUE_APP_SENTRY_DSN: \${VUE_APP_SENTRY_DSN_FRONTEND_USER}
        VUE_APP_GOOGLE_ANALYTICS_ID: \${VUE_APP_GOOGLE_ANALYTICS_ID}
    container_name: ${PROJECT_NAME,,}_frontend_user
    volumes:
      - ./frontend/user_interface:/app
      - /app/node_modules
    ports:
      - "3001:8080" # Assuming Vue dev server runs on 8080, mapping to 3001 on host
    networks:
      - frontend_network
    restart: unless-stopped
    # depends_on:
    #   - backend

  nginx:
    image: nginx:1.25-alpine
    container_name: ${PROJECT_NAME,,}_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./config/nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./config/nginx/conf.d:/etc/nginx/conf.d:ro
      # For production, mount built static assets:
      # - ./frontend/admin_dashboard/build:/var/www/html/admin
      # - ./frontend/user_interface/dist:/var/www/html/user
      - ./logs/nginx:/var/log/nginx
      # - ./config/certs:/etc/nginx/certs:ro # For SSL
    networks:
      - frontend_network
    depends_on: # Nginx proxies to backend and can serve static frontend builds
      - backend
      # - frontend_admin # Only if Nginx is proxying to the dev server, not typical for prod
      # - frontend_user
    restart: unless-stopped

networks:
  backend_network:
    driver: bridge
  frontend_network:
    driver: bridge

volumes:
  postgres_data:
    name: ${PROJECT_NAME,,}_postgres_data
  redis_data:
    name: ${PROJECT_NAME,,}_redis_data
EOF
    echo "Docker Compose file created."
}

# Function to create placeholder Backend Dockerfile and supporting files
create_backend_files() {
    echo "Creating Backend Dockerfile and placeholder files..."
    # Backend Dockerfile
    cat <<EOF > "$BASE_DIR/backend/Dockerfile"
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on

WORKDIR /app

# Install system dependencies (e.g., for psycopg2, Pillow)
# RUN apt-get update && apt-get install -y --no-install-recommends \
#     build-essential libpq-dev ffmpeg \
#     && apt-get clean && rm -rf /var/lib/apt/lists/*

COPY ./requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# For development, we mount the app code. For production, you'd COPY it.
# COPY . .
# RUN chmod +x ./scripts/start.sh
# ENTRYPOINT ["./scripts/start.sh"] # For production with Gunicorn/Uvicorn

# Default command for dev (often overridden in docker-compose)
# CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
EOF

    # Backend requirements.txt
    cat <<EOF > "$BASE_DIR/backend/requirements.txt"
# Core FastAPI & Server
fastapi[all]>=0.100.0
uvicorn[standard]>=0.23.0
gunicorn>=21.2.0 # For production
python-dotenv>=1.0.0
watchfiles>=0.19.0 # For Celery auto-reload

# Database (PostgreSQL)
sqlalchemy[asyncio]>=2.0.0 # For async ORM operations
asyncpg>=0.27.0 # Async PostgreSQL driver
alembic>=1.11.0 # For database migrations
psycopg2-binary # Still needed by some tools or sync parts of Alembic

# Authentication & Security
python-jose[cryptography]>=3.3.0 # For JWT
passlib[bcrypt]>=1.7.4 # For password hashing
python-multipart # For file uploads

# Celery (Task Queue)
celery[redis,eventlet]>=5.3.0
# flower>=1.2.0 # Optional: Celery monitoring tool
django-celery-beat # If using DatabaseScheduler for Celery Beat

# API Interaction
requests>=2.31.0
httpx[http2]>=0.24.0 # Async HTTP client

# Video & Image Processing (examples, add specific ones)
# Pillow>=9.0.0 # For image manipulation (thumbnails)
# opencv-python-headless # For more advanced video processing
# ffmpeg-python # Python bindings for ffmpeg

# Third-party Service SDKs (examples)
# boto3 # For AWS S3
# mailgunner # For Mailgun (or use requests)
# sentry-sdk[fastapi,celery]

# Utilities
# pydantic-settings # For loading settings from .env into Pydantic models

# Add other dependencies based on your plan (Linkvertise, social media SDKs, etc.)
EOF

    # Placeholder main.py for FastAPI
    cat <<EOF > "$BASE_DIR/backend/app/main.py"
import os
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from celery import Celery

# from app.core.config import settings # If using Pydantic settings
from app.api.v1.api_router import api_router as api_router_v1
# from app.core.database import engine, Base # If using SQLAlchemy
# from app.models import user_models, video_models # Import models to create tables

# Base.metadata.create_all(bind=engine) # Create DB tables if they don't exist

# Load .env file (especially for local development if not using Pydantic settings)
# For Docker, env vars are usually passed directly by Docker Compose
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env') # Adjust path if main.py moves
load_dotenv(dotenv_path=env_path)

app = FastAPI(
    title=os.getenv("PROJECT_NAME", "Video Streaming Tube Site"),
    openapi_url=f"{os.getenv('API_V1_STR', '/api/v1')}/openapi.json",
    # Add other FastAPI app configurations here
    # version="0.1.0",
    # description="Detailed API for the Video Streaming Tube Site",
)

# CORS Middleware
origins_str = os.getenv("BACKEND_CORS_ORIGINS", '["http://localhost:3000","http://localhost:3001"]')
try:
    origins = eval(origins_str) # Be careful with eval, ensure input is safe
except:
    origins = ["http://localhost:3000", "http://localhost:3001"] # Fallback

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(api_router_v1, prefix=os.getenv("API_V1_STR", "/api/v1"))

# Celery App Configuration
# Ensure broker and backend URLs are correctly loaded from environment variables
celery_app = Celery(
    __name__, # Use app name for the Celery app
    broker=os.getenv("CELERY_BROKER_URL"),
    backend=os.getenv("CELERY_RESULT_BACKEND")
)
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    # Optional: Autodiscover tasks from modules named 'tasks.py' within installed apps/modules
    # imports=('app.tasks.video_tasks', 'app.tasks.notification_tasks', 'app.tasks.social_media_tasks')
)
# If you have a tasks.py in each module (e.g., app.videos.tasks), Celery can auto-discover them.
# Example: celery_app.autodiscover_tasks(['app.videos', 'app.users'])

@app.on_event("startup")
async def startup_event():
    # Perform any startup tasks here (e.g., connect to DB if not done at module level)
    print("FastAPI application startup complete.")
    # Initialize Sentry if DSN is provided
    # sentry_dsn = os.getenv("SENTRY_DSN_BACKEND")
    # if sentry_dsn:
    #     import sentry_sdk
    #     from sentry_sdk.integrations.fastapi import FastApiIntegration
    #     from sentry_sdk.integrations.celery import CeleryIntegration
    #     sentry_sdk.init(
    #         dsn=sentry_dsn,
    #         integrations=[FastApiIntegration(), CeleryIntegration()],
    #         traces_sample_rate=1.0, # Adjust in production
    #         environment=os.getenv("ENVIRONMENT", "development")
    #     )
    #     print("Sentry initialized for backend.")


@app.get("/")
async def root():
    return {"message": f"Welcome to the {os.getenv('PROJECT_NAME')} API. Docs at /docs or /redoc."}

# Placeholder for Celery tasks (can be in separate files like app/tasks/video_tasks.py)
# @celery_app.task(name="example_task")
# def example_task(x, y):
#     return x + y

if __name__ == "__main__":
    # This is for running locally without Uvicorn CLI directly, Uvicorn in Docker Compose is preferred
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)

EOF
    # Placeholder API router
    cat <<EOF > "$BASE_DIR/backend/app/api/v1/api_router.py"
from fastapi import APIRouter
# Import endpoint routers here
# from .endpoints import auth, users, videos, content_management, monetization, social, seo

api_router = APIRouter()

# Include endpoint routers
# api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
# api_router.include_router(users.router, prefix="/users", tags=["User Management"])
# api_router.include_router(videos.router, prefix="/videos", tags=["Video Management"])
# api_router.include_router(content_management.router, prefix="/content", tags=["Content Management"])
# api_router.include_router(monetization.router, prefix="/monetization", tags=["Monetization"])
# api_router.include_router(social.router, prefix="/social", tags=["Social Sharing"])
# api_router.include_router(seo.router, prefix="/seo", tags=["SEO"])

# Add a health check endpoint
@api_router.get("/health", status_code=200)
def health_check():
    return {"status": "healthy"}
EOF

    # Placeholder Celery tasks file (example)
    cat <<EOF > "$BASE_DIR/backend/app/tasks/video_tasks.py"
from app.main import celery_app # Assuming celery_app is in main.py or a central config
import time
import os

@celery_app.task(name="process_new_video_upload")
def process_new_video_upload(video_id: int, original_filepath: str):
    print(f"Starting processing for video ID: {video_id} at {original_filepath}")
    # 1. Validate video file
    # 2. Extract metadata (duration, resolution) - use ffmpeg or similar
    # 3. Generate thumbnails (e.g., using ffmpeg, Pillow)
    # 4. Transcode to different resolutions for adaptive bitrate streaming (optional, complex)
    # 5. Upload to StreamTape
    #    streamtape_api_login = os.getenv("STREAMTAPE_API_LOGIN")
    #    streamtape_api_key = os.getenv("STREAMTAPE_API_KEY")
    #    print(f"Uploading {original_filepath} to StreamTape...")
    #    time.sleep(10) # Simulate upload
    #    streamtape_url = "simulated_streamtape_url"
    # 6. Upload to Doodstream (if applicable)
    #    doodstream_api_key = os.getenv("DOODSTREAM_API_KEY")
    #    print(f"Uploading {original_filepath} to Doodstream...")
    #    time.sleep(10) # Simulate upload
    #    doodstream_url = "simulated_doodstream_url"
    # 7. Update video record in database with status, StreamTape URL, Doodstream URL, thumbnails, metadata
    print(f"Finished processing for video ID: {video_id}. Streamtape: {streamtape_url}, Dood: {doodstream_url}")
    return {"video_id": video_id, "status": "processed", "streamtape_url": streamtape_url}

@celery_app.task(name="generate_seo_metadata_for_video")
def generate_seo_metadata_for_video(video_id: int, video_title: str, video_description: str):
    print(f"Generating SEO metadata for video ID: {video_id}")
    # openrouter_api_key = os.getenv("OPENROUTER_AI_API_KEY")
    # Call OpenRouter.ai API to generate title, description, tags
    # time.sleep(5) # Simulate AI call
    seo_title = f"AI: Awesome {video_title}"
    seo_description = f"AI: This is an amazing video about {video_title}. {video_description}"
    seo_tags = ["ai_tag1", "ai_tag2"]
    # Update video record in database with SEO metadata
    print(f"SEO metadata generated for video ID: {video_id}")
    return {"video_id": video_id, "seo_title": seo_title, "seo_description": seo_description, "seo_tags": seo_tags}
EOF
    echo "Backend Dockerfile and placeholder files created."
}

# Function to create placeholder Frontend Dockerfiles and basic structure
create_frontend_files() {
    echo "Creating Frontend Dockerfiles and placeholder files..."

    # --- Admin Dashboard (React) ---
    cat <<EOF > "$BASE_DIR/frontend/admin_dashboard/Dockerfile.dev"
# Dockerfile.dev for React Admin Dashboard (Development)
FROM node:18-alpine

WORKDIR /app

# Copy package.json and package-lock.json (or yarn.lock)
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the application code
# COPY . . # Usually mounted via volume in dev for hot-reloading

# Expose port (React default is 3000)
EXPOSE 3000

# Command to start the development server
CMD ["npm", "start"]
EOF

    cat <<EOF > "$BASE_DIR/frontend/admin_dashboard/Dockerfile.prod"
# Dockerfile.prod for React Admin Dashboard (Production)
# Build stage
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

# Pass build arguments from .env if needed for production build
ARG REACT_APP_API_BASE_URL
ENV REACT_APP_API_BASE_URL=\$REACT_APP_API_BASE_URL
ARG REACT_APP_SENTRY_DSN
ENV REACT_APP_SENTRY_DSN=\$REACT_APP_SENTRY_DSN
ARG REACT_APP_GOOGLE_ANALYTICS_ID
ENV REACT_APP_GOOGLE_ANALYTICS_ID=\$REACT_APP_GOOGLE_ANALYTICS_ID

RUN npm run build

... # Production stage (serve with Nginx)
... FROM nginx:1.25-alpine
... COPY --from=build /app/build /usr/share/nginx/html
... # COPY nginx.conf /etc/nginx/conf.d/default.conf # Optional: custom Nginx config for this app
... EXPOSE 80
... CMD ["nginx", "-g", "daemon off;"]
... EOF
... 
...     cat <<EOF > "$BASE_DIR/frontend/admin_dashboard/package.json"
... {
...   "name": "admin-dashboard",
...   "version": "0.1.0",
...   "private": true,
...   "dependencies": {
...     "react": "^18.2.0",
...     "react-dom": "^18.2.0",
...     "react-router-dom": "^6.15.0",
...     "axios": "^1.5.0"
...     # Add other React dependencies: state management (Redux, Zustand), UI libraries (Material-UI, Ant Design), etc.
...     # "sentry-sdk": "for frontend error tracking"
...   },
...   "scripts": {
...     "start": "react-scripts start", # Assuming create-react-app or similar setup
...     "build": "react-scripts build",
...     "test": "react-scripts test",
...     "eject": "react-scripts eject"
...   },
...   "eslintConfig": {
...     "extends": ["react-app", "react-app/jest"]
...   },
...   "browserslist": {
...     "production": [">0.2%", "not dead", "not op_mini all"],
...     "development": ["last 1 chrome version", "last 1 firefox version", "last 1 safari version"]
...   },
...   "devDependencies": {
...     "react-scripts": "5.0.1" # Or your chosen React toolchain
...   }
... }
... EOF
    echo "Created Admin Dashboard (React) placeholder files."
    echo "Note: You'll need to initialize a React project (e.g., with create-react-app) in $BASE_DIR/frontend/admin_dashboard/ or adapt."

    # --- User Interface (Vue.js) ---
    cat <<EOF > "$BASE_DIR/frontend/user_interface/Dockerfile.dev"
# Dockerfile.dev for Vue.js User Interface (Development)
FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm install

# COPY . .

EXPOSE 8080 # Vue CLI default port

CMD ["npm", "run", "serve"]
EOF

    cat <<EOF > "$BASE_DIR/frontend/user_interface/Dockerfile.prod"
# Dockerfile.prod for Vue.js User Interface (Production)
# Build stage
FROM node:18-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .

ARG VUE_APP_API_BASE_URL
ENV VUE_APP_API_BASE_URL=\$VUE_APP_API_BASE_URL
ARG VUE_APP_SENTRY_DSN
ENV VUE_APP_SENTRY_DSN=\$VUE_APP_SENTRY_DSN
ARG VUE_APP_GOOGLE_ANALYTICS_ID
ENV VUE_APP_GOOGLE_ANALYTICS_ID=\$VUE_APP_GOOGLE_ANALYTICS_ID

RUN npm run build

# Production stage
FROM nginx:1.25-alpine
COPY --from=build /app/dist /usr/share/nginx/html
# COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
EOF

    cat <<EOF > "$BASE_DIR/frontend/user_interface/package.json"
{
  "name": "user-interface",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "serve": "vue-cli-service serve", # Assuming Vue CLI
    "build": "vue-cli-service build",
    "lint": "vue-cli-service lint"
  },
  "dependencies": {
    "vue": "^3.3.4",
    "vue-router": "^4.2.4",
    "axios": "^1.5.0",
    "core-js": "^3.32.0"
    # Add other Vue dependencies: state management (Pinia, Vuex), UI libraries (Vuetify, Element Plus), etc.
  },
  "devDependencies": {
    "@vue/cli-plugin-babel": "~5.0.0",
    "@vue/cli-plugin-eslint": "~5.0.0",
    "@vue/cli-plugin-router": "~5.0.0",
    "@vue/cli-service": "~5.0.0",
    "eslint": "^7.32.0",
    "eslint-plugin-vue": "^8.0.3"
  }
}
EOF
    echo "Created User Interface (Vue.js) placeholder files."
    echo "Note: You'll need to initialize a Vue project (e.g., with Vue CLI) in $BASE_DIR/frontend/user_interface/ or adapt."
}

# Function to create placeholder Nginx configuration
create_nginx_files() {
    echo "Creating Nginx configuration files..."
    # Main nginx.conf
    cat <<EOF > "$BASE_DIR/config/nginx/nginx.conf"
user nginx;
worker_processes auto; # Or set to number of CPU cores
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    log_format main '\$remote_addr - \$remote_user [\$time_local] "\$request" '
                      '\$status \$body_bytes_sent "\$http_referer" '
                      '"\$http_user_agent" "\$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    server_tokens off; # Security: Hide Nginx version

    # Gzip Settings
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_buffers 16 8k;
    gzip_http_version 1.1;
    gzip_min_length 256;
    gzip_types text/plain text/css application/json application/javascript application/x-javascript text/xml application/xml application/xml+rss text/javascript image/svg+xml application/vnd.ms-fontobject application/x-font-ttf font/opentype;

    # Include other configs
    include /etc/nginx/conf.d/*.conf;
    # include /etc/nginx/sites-enabled/*; # If using sites-available/sites-enabled pattern
}
EOF

    # Default site config (example, adjust for your needs)
    # This will need to be more sophisticated to handle two frontends and the API
    cat <<EOF > "$BASE_DIR/config/nginx/conf.d/default.conf"
# Main server block for handling API and potentially redirecting to frontends
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name _; # Catch-all, or replace with your primary domain

    # API proxy
    location /api/ {
        proxy_pass http://backend:8000; # 'backend' is the service name in docker-compose
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade; # For WebSockets if used
        proxy_set_header Connection "upgrade";
        proxy_buffering off;
        # Add rate limiting here if desired at Nginx level
    }

    # Placeholder for Admin Dashboard (served on /admin path or subdomain)
    # For production, this would point to static build files.
    # For development, you might proxy to the dev server if not accessing directly by port.
    location /admin {
        # Example for serving static build:
        # alias /var/www/html/admin; # Mount point for admin_dashboard/build
        # try_files \$uri \$uri/ /admin/index.html;

        # Example for proxying to dev server (if admin runs on 3000):
        proxy_pass http://frontend_admin:3000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Placeholder for User Interface (served on root or /user path or subdomain)
    # For production, this would point to static build files.
    location / { # Assuming user interface is the default
        # Example for serving static build:
        # alias /var/www/html/user; # Mount point for user_interface/dist
        # try_files \$uri \$uri/ /index.html;

        # Example for proxying to dev server (if user UI runs on 8080, mapped to 3001 by Docker):
        proxy_pass http://frontend_user:8080; # Proxy to container's internal port
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # SSL Configuration (Uncomment and configure for HTTPS)
    # listen 443 ssl http2;
    # listen [::]:443 ssl http2;
    # server_name yourdomain.com www.yourdomain.com;
    # ssl_certificate /etc/nginx/certs/yourdomain.com.fullchain.pem;
    # ssl_certificate_key /etc/nginx/certs/yourdomain.com.privkey.pem;
    # include /etc/nginx/conf.d/ssl_params.conf; # File with strong SSL parameters

    # Security headers (add as needed)
    # add_header X-Frame-Options "SAMEORIGIN" always;
    # add_header X-XSS-Protection "1; mode=block" always;
    # add_header X-Content-Type-Options "nosniff" always;
    # add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    # add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' https://ssl.google-analytics.com; img-src 'self' data: https://www.google-analytics.com; style-src 'self' 'unsafe-inline'; font-src 'self'; connect-src 'self' http://localhost:8000 https://www.google-analytics.com;" always;

    # Error pages
    # error_page 500 502 503 504 /50x.html;
    # location = /50x.html {
    #     root /usr/share/nginx/html; # Or a custom error page directory
    # }
}
EOF
    echo "Nginx configuration files created. You will need to customize nginx/conf.d/default.conf extensively for production."
}

# Function to create a placeholder database initialization script
create_db_init_script() {
    echo "Creating placeholder database initialization script ($BASE_DIR/scripts/init-db.sh)..."
    cat <<EOF > "$BASE_DIR/scripts/init-db.sh"
#!/bin/bash
set -e

# This script will be executed when the PostgreSQL container starts for the first time if the data directory is empty.
# It's useful for creating extensions, additional roles, or initial schema if not handled by Alembic/migrations.

psql -v ON_ERROR_STOP=1 --username "\$POSTGRES_USER" --dbname "\$POSTGRES_DB" <<-EOSQL
    -- Example: Create an extension if it doesn't exist (e.g., for UUIDs)
    CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
    CREATE EXTENSION IF NOT EXISTS "pgcrypto"; -- For gen_random_uuid()

    -- Alembic will handle table creation, but you could add other DB-level setup here.
    -- For example, creating specific roles for read-only access if needed.
    -- CREATE ROLE readonly_user LOGIN PASSWORD 'your_secure_password';
    -- GRANT CONNECT ON DATABASE "\${POSTGRES_DB}" TO readonly_user;
    -- GRANT USAGE ON SCHEMA public TO readonly_user;
    -- GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_user; -- For existing tables
    -- ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_user; -- For future tables

    -- Grant all privileges on the database to the main user (already default but explicit)
    GRANT ALL PRIVILEGES ON DATABASE "\${POSTGRES_DB}" TO "\${POSTGRES_USER}";
EOSQL

echo "PostgreSQL initialization script finished."
EOF
    chmod +x "$BASE_DIR/scripts/init-db.sh"
    echo "Placeholder database initialization script created."
}

# --- Main Execution ---
main() {
    echo "--- Starting Comprehensive Project Setup for: $PROJECT_NAME ---"
    echo "This script will generate a detailed project structure based on your implementation plan."
    echo "Base directory: $BASE_DIR"
    echo ""

    if [ -d "$BASE_DIR" ]; then
        read -p "Directory $BASE_DIR already exists. Overwrite? (y/N): " confirm_overwrite
        if [[ "$confirm_overwrite" != "y" && "$confirm_overwrite" != "Y" ]]; then
            echo "Aborted by user."
            exit 1
        fi
        echo "Overwriting existing directory..."
        rm -rf "$BASE_DIR"
    fi

    check_dependencies
    init_project_structure # Creates the detailed directory tree
    create_env_file # Creates .env with all placeholders
    create_docker_compose_file # Creates docker-compose.yml
    create_backend_files # Creates backend Dockerfile, requirements.txt, placeholder FastAPI app
    create_frontend_files # Creates frontend Dockerfiles, package.json placeholders
    create_nginx_files # Creates Nginx configuration files
    create_db_init_script # Creates placeholder DB init script

    echo ""
    echo "--- $PROJECT_NAME Project Scaffolding Complete! ---"
    echo ""
    echo "Next Steps (Crucial!):"
    echo "1.  **Review and Update Configuration**: Open '$ENV_FILE' and fill in ALL placeholders with your actual API keys, secrets, domain names, and service configurations."
    echo "2.  **Initialize Frontend Projects**: "
    echo "    - Navigate to '$BASE_DIR/frontend/admin_dashboard/' and initialize your React project (e.g., using 'npx create-react-app . --template typescript' or your preferred setup)."
    echo "    - Navigate to '$BASE_DIR/frontend/user_interface/' and initialize your Vue.js project (e.g., using 'vue create .' or your preferred setup)."
    echo "    - Ensure their package.json scripts match what's in the Dockerfiles (start/serve, build)."
    echo "3.  **Develop Backend Logic**: Flesh out the FastAPI application in '$BASE_DIR/backend/app/'."
    echo "    - Define SQLAlchemy models in 'app/models/' and Pydantic schemas in 'app/schemas/'."
    echo "    - Implement Alembic migrations for database schema changes ('alembic init alembic' in backend dir, configure env.py)."
    echo "    - Write business logic in 'app/services/' and API endpoints in 'app/api/v1/endpoints/'."
    echo "    - Develop Celery tasks in 'app/tasks/' for background processing."
    echo "4.  **Develop Frontend Applications**: Build out the React admin dashboard and Vue.js user interface."
    echo "5.  **Customize Dockerfiles**: Adjust '$BASE_DIR/backend/Dockerfile', '$BASE_DIR/frontend/admin_dashboard/Dockerfile.*', and '$BASE_DIR/frontend/user_interface/Dockerfile.*' as your applications evolve (e.g., adding system dependencies)."
    echo "6.  **Configure Nginx**: Extensively customize '$BASE_DIR/config/nginx/conf.d/default.conf' for your domain(s), SSL, and routing between the API and multiple frontends, especially for production."
    echo "7.  **Implement Testing**: Write unit, integration, and e2e tests in the '$BASE_DIR/tests/' directory."
    echo "8.  **Write Documentation**: Populate the '$BASE_DIR/docs/' directory."
    echo "9.  **CI/CD Pipeline**: Set up a CI/CD pipeline (GitHub Actions, GitLab CI, Jenkins) using the Dockerfiles for building and deploying."
    echo ""
    echo "To start the development environment (after frontend initializations):"
    echo "  cd \"$BASE_DIR\""
    echo "  docker-compose up --build -d"
    echo ""
    echo "To view logs:"
    echo "  docker-compose logs -f <service_name> (e.g., backend, celery_worker, frontend_admin)"
    echo ""
    echo "To stop the services:"
    echo "  docker-compose down"
    echo "--------------------------------------------------------------------"
}

# Run the main function
main
SyntaxError: multiple statements found while compiling a single statement

run main
SyntaxError: invalid syntax
[DEBUG ON]
[DEBUG OFF]
run main
