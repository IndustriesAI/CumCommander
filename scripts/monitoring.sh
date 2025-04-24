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

# Resource usage
print_header "Resource Usage"
kubectl top pods -n $NAMESPACE

# Check recent logs for API server
print_header "Recent API Logs"
kubectl logs --tail=20 deployment/vibestream-api -n $NAMESPACE

# Check recent logs for worker
print_header "Recent Worker Logs"
kubectl logs --tail=20 deployment/vibestream-worker -n $NAMESPACE

# Check recent logs for Crux worker
print_header "Recent Crux Worker Logs"
kubectl logs --tail=20 deployment/vibestream-crux-worker -n $NAMESPACE

# Check database status
print_header "Database Status"
DB_POD=$(kubectl get pods -n $NAMESPACE -l app=vibestream,tier=database -o jsonpath='{.items[0].metadata.name}')
if [ -n "$DB_POD" ]; then
    echo "Database pod: $DB_POD"
    kubectl exec $DB_POD -n $NAMESPACE -- pg_isready -U postgres && echo "✅ Database is ready" || echo "❌ Database not ready"
else
    echo "❌ No database pod found"
fi

# Health check
print_header "Health Check"
echo "Checking API health..."
API_POD=$(kubectl get pods -n $NAMESPACE -l app=vibestream,tier=backend -o jsonpath='{.items[0].metadata.name}')
if [ -n "$API_POD" ]; then
    kubectl exec $API_POD -n $NAMESPACE -- curl -s http://localhost:5000/health | grep -q "ok" && echo "✅ API is healthy" || echo "❌ API health check failed"
else
    echo "❌ No API pod found"
fi

# Check Redis connectivity
print_header "Redis Status"
REDIS_POD=$(kubectl get pods -n $NAMESPACE -l app=vibestream,tier=cache -o jsonpath='{.items[0].metadata.name}')
if [ -n "$REDIS_POD" ]; then
    kubectl exec $REDIS_POD -n $NAMESPACE -- redis-cli ping | grep -q "PONG" && echo "✅ Redis is responding" || echo "❌ Redis health check failed"
else
    echo "❌ No Redis pod found"
fi

echo ""
echo "✅ Monitoring complete"
echo ""
echo "📊 For continuous monitoring:"
echo "- kubectl get pods -n $NAMESPACE -w"
echo "- kubectl logs -f deployment/vibestream-api -n $NAMESPACE"
echo "- kubectl top pods -n $NAMESPACE --watch"
echo ""
echo "🔎 For troubleshooting:"
echo "- kubectl describe pod POD_NAME -n $NAMESPACE"
echo "- kubectl exec -it POD_NAME -n $NAMESPACE -- /bin/bash"