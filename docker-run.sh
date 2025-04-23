#!/bin/bash

# Docker setup and run script for VibeStream

# Print colored messages
function print_message() {
  COLOR='\033[0;36m' # Cyan
  NC='\033[0m' # No Color
  echo -e "${COLOR}$1${NC}"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
  echo "Docker is not installed. Please install Docker first."
  exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
  echo "Docker Compose is not installed. Please install Docker Compose first."
  exit 1
fi

# Make sure Docker daemon is running
if ! docker info &> /dev/null; then
  echo "Docker daemon is not running. Please start Docker first."
  exit 1
fi

print_message "Starting VibeStream services..."

# Build and start services
docker-compose up -d --build

# Check if services are running
if [ $? -eq 0 ]; then
  print_message "\n✅ VibeStream services are running:"
  print_message "- API: http://localhost:8000"
  print_message "- Frontend: http://localhost:3000"
  print_message "- PostgreSQL: localhost:5432"
  
  print_message "\nTo view logs:"
  print_message "docker-compose logs -f"
  
  print_message "\nTo stop services:"
  print_message "docker-compose down"
else
  echo "❌ Failed to start services. Check the logs for more information."
  exit 1
fi