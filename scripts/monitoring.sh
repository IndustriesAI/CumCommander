#!/bin/bash

# Exit on any error
set -e

# Setup variables
NAMESPACE="vibestream"

# Function to print headers
print_header() {
    echo "===================================================="
    echo "  $1"
    echo "===================================================="
}

echo "🔍 Monitoring VibeStream Platform..."

# Check deployments status
print_header "Deployment Status"
kubectl get deployments -n $NAMESPACE

# Check pods status
print_header "Pod Status"
kubectl get pods -n $NAMESPACE

# Check services
print_header "Services"
kubectl get services -n $NAMESPACE

# Check persistent volume claims
print_header "Persistent Volume Claims"
kubectl get pvc -n $NAMESPACE

# Check ingress
print_header "Ingress"
kubectl get ingress -n $NAMESPACE

# Check recent logs for backend
print_header "Recent Backend Logs"
kubectl logs --tail=20 deployment/backend -n $NAMESPACE

# Check recent logs for worker
print_header "Recent Worker Logs"
kubectl logs --tail=20 deployment/worker -n $NAMESPACE

# Health check
print_header "Health Check"
echo "Checking backend health..."
BACKEND_POD=$(kubectl get pods -n $NAMESPACE -l app=backend -o jsonpath='{.items[0].metadata.name}')
if [ -n "$BACKEND_POD" ]; then
    kubectl exec $BACKEND_POD -n $NAMESPACE -- curl -s http://localhost:8000/health | grep -q "ok" && echo "✅ Backend is healthy" || echo "❌ Backend health check failed"
else
    echo "❌ No backend pod found"
fi

echo ""
echo "✅ Monitoring complete"
echo "For live logs, run: kubectl logs -f deployment/backend -n $NAMESPACE"
echo "For detailed pod info: kubectl describe pod POD_NAME -n $NAMESPACE"