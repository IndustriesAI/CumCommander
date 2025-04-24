#!/bin/bash

# Exit on any error
set -e

echo "🚀 Deploying VibeStream Platform..."

# Load environment variables
source .env 2>/dev/null || true

# Setup variables
NAMESPACE="vibestream"

# Check for required variables
if [ -z "$STREAMTAPE_LOGIN" ] || [ -z "$STREAMTAPE_KEY" ] || [ -z "$DOODSTREAM_API_KEY" ]; then
  echo "❌ Required API credentials are missing!"
  echo "Please make sure the following environment variables are set:"
  echo "- STREAMTAPE_LOGIN"
  echo "- STREAMTAPE_KEY"
  echo "- DOODSTREAM_API_KEY"
  exit 1
fi

# Ensure kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl is not installed. Please install kubectl first."
    exit 1
fi

# Check if connected to Kubernetes cluster
if ! kubectl cluster-info &> /dev/null; then
    echo "❌ Not connected to a Kubernetes cluster. Please configure kubectl."
    exit 1
fi

# Create namespace if it doesn't exist
kubectl create namespace $NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

# Build and tag Docker images
if [[ "$1" == "--build" ]]; then
  echo "🔨 Building Docker images..."
  
  # Build Docker images
  docker build -t vibestream/api:latest -f docker/Dockerfile.api .
  docker build -t vibestream/frontend:latest -f docker/Dockerfile.frontend .
  docker build -t vibestream/crux:latest -f docker/Dockerfile.crux .

  # Tag images with timestamp
  TIMESTAMP=$(date +%Y%m%d%H%M%S)
  docker tag vibestream/api:latest vibestream/api:$TIMESTAMP
  docker tag vibestream/frontend:latest vibestream/frontend:$TIMESTAMP
  docker tag vibestream/crux:latest vibestream/crux:$TIMESTAMP

  # Push Docker images
  echo "📤 Pushing Docker images to registry..."
  docker push vibestream/api:latest
  docker push vibestream/api:$TIMESTAMP
  docker push vibestream/frontend:latest
  docker push vibestream/frontend:$TIMESTAMP
  docker push vibestream/crux:latest
  docker push vibestream/crux:$TIMESTAMP
fi

# Create secrets
echo "🔑 Creating Kubernetes secrets..."

# Create database secrets
kubectl create secret generic vibestream-secrets \
  --namespace=$NAMESPACE \
  --from-literal=db_user=$PGUSER \
  --from-literal=db_password=$PGPASSWORD \
  --from-literal=secret_key="${SECRET_KEY:-$(openssl rand -hex 32)}" \
  --from-literal=session_secret="${SESSION_SECRET:-$(openssl rand -hex 32)}" \
  --from-literal=streamtape_login=$STREAMTAPE_LOGIN \
  --from-literal=streamtape_key=$STREAMTAPE_KEY \
  --from-literal=doodstream_api_key=$DOODSTREAM_API_KEY \
  --dry-run=client -o yaml | kubectl apply -f -

# Create social media secrets if available
kubectl create secret generic vibestream-social-secrets \
  --namespace=$NAMESPACE \
  --from-literal=twitter_api_key="${TWITTER_API_KEY:-""}" \
  --from-literal=twitter_api_secret="${TWITTER_API_SECRET:-""}" \
  --from-literal=twitter_access_token="${TWITTER_ACCESS_TOKEN:-""}" \
  --from-literal=twitter_access_token_secret="${TWITTER_ACCESS_TOKEN_SECRET:-""}" \
  --from-literal=facebook_app_id="${FACEBOOK_APP_ID:-""}" \
  --from-literal=facebook_app_secret="${FACEBOOK_APP_SECRET:-""}" \
  --from-literal=facebook_page_id="${FACEBOOK_PAGE_ID:-""}" \
  --from-literal=facebook_page_access_token="${FACEBOOK_PAGE_ACCESS_TOKEN:-""}" \
  --dry-run=client -o yaml | kubectl apply -f -

# Create email secrets if available
kubectl create secret generic vibestream-email-secrets \
  --namespace=$NAMESPACE \
  --from-literal=sendgrid_api_key="${SENDGRID_API_KEY:-""}" \
  --dry-run=client -o yaml | kubectl apply -f -

# Apply Kubernetes configurations
echo "⚙️ Applying Kubernetes configurations..."

kubectl apply -f k8s/configmap.yaml -n $NAMESPACE
kubectl apply -f k8s/postgres-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/redis-deployment.yaml -n $NAMESPACE

# Wait for database and redis to be ready
echo "⏳ Waiting for database and redis to be ready..."
kubectl rollout status deployment/vibestream-postgres -n $NAMESPACE || true
kubectl rollout status deployment/vibestream-redis -n $NAMESPACE || true

# Deploy application components
kubectl apply -f k8s/backend-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/worker-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/frontend-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/ingress.yaml -n $NAMESPACE

echo "⏳ Waiting for deployments to be ready..."
kubectl rollout status deployment/vibestream-api -n $NAMESPACE
kubectl rollout status deployment/vibestream-worker -n $NAMESPACE
kubectl rollout status deployment/vibestream-crux-worker -n $NAMESPACE
kubectl rollout status deployment/vibestream-frontend -n $NAMESPACE

echo "✅ Deployment completed successfully!"
echo "🌐 Access the application at: https://vibestream.com"
echo "🌐 Access the API at: https://api.vibestream.com"
echo "🌐 Access the admin panel at: https://admin.vibestream.com"

echo ""
echo "💡 You can monitor the application using:"
echo "  kubectl get pods -n $NAMESPACE"
echo "  kubectl logs -f deployment/vibestream-api -n $NAMESPACE"
echo ""
echo "🔄 To restart a deployment, use:"
echo "  kubectl rollout restart deployment/vibestream-api -n $NAMESPACE"