#!/bin/bash

# Exit on any error
set -e

echo "🚀 Deploying VibeStream Platform..."

# Setup variables
NAMESPACE="vibestream"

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

# Create secrets
echo "🔑 Creating Kubernetes secrets..."

# Create database secrets
kubectl create secret generic db-secrets \
  --namespace=$NAMESPACE \
  --from-literal=postgres_user=$DB_USER \
  --from-literal=postgres_password=$DB_PASSWORD \
  --dry-run=client -o yaml | kubectl apply -f -

# Create application secrets
kubectl create secret generic app-secrets \
  --namespace=$NAMESPACE \
  --from-literal=secret_key=$SECRET_KEY \
  --from-literal=nextauth_secret=$NEXTAUTH_SECRET \
  --from-literal=streamtape_login=$STREAMTAPE_LOGIN \
  --from-literal=streamtape_key=$STREAMTAPE_KEY \
  --from-literal=linkvertize_api_key=$LINKVERTIZE_API_KEY \
  --dry-run=client -o yaml | kubectl apply -f -

# Create social media secrets
kubectl create secret generic social-secrets \
  --namespace=$NAMESPACE \
  --from-literal=twitter_api_key=$TWITTER_API_KEY \
  --from-literal=twitter_api_secret=$TWITTER_API_SECRET \
  --from-literal=twitter_access_token=$TWITTER_ACCESS_TOKEN \
  --from-literal=twitter_access_secret=$TWITTER_ACCESS_SECRET \
  --from-literal=reddit_client_id=$REDDIT_CLIENT_ID \
  --from-literal=reddit_client_secret=$REDDIT_CLIENT_SECRET \
  --from-literal=telegram_bot_token=$TELEGRAM_BOT_TOKEN \
  --from-literal=telegram_chat_id=$TELEGRAM_CHAT_ID \
  --from-literal=discord_bot_token=$DISCORD_BOT_TOKEN \
  --from-literal=discord_channel_id=$DISCORD_CHANNEL_ID \
  --dry-run=client -o yaml | kubectl apply -f -

# Create email service secrets
kubectl create secret generic email-secrets \
  --namespace=$NAMESPACE \
  --from-literal=sendgrid_api_key=$SENDGRID_API_KEY \
  --dry-run=client -o yaml | kubectl apply -f -

# Apply Kubernetes configurations
echo "⚙️ Applying Kubernetes configurations..."

kubectl apply -f k8s/configmap.yaml -n $NAMESPACE
kubectl apply -f k8s/postgres-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/redis-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/backend-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/worker-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/frontend-deployment.yaml -n $NAMESPACE
kubectl apply -f k8s/ingress.yaml -n $NAMESPACE

echo "⏳ Waiting for deployments to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/backend -n $NAMESPACE
kubectl wait --for=condition=available --timeout=300s deployment/frontend -n $NAMESPACE
kubectl wait --for=condition=available --timeout=300s deployment/worker -n $NAMESPACE

echo "✅ Deployment completed successfully!"
echo "🌐 Access the application at: https://vibestream.com"
echo "🌐 Access the API at: https://api.vibestream.com"