#!/bin/bash

# Schess Backend Setup Script

echo "🎮 Schess Chess Training - Backend Setup"
echo "========================================"

# Check if .env exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration before continuing"
    read -p "Press enter to continue..."
fi

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Start services
echo "🚀 Starting Docker services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to be ready..."
sleep 10

# Pull Ollama model
echo "🤖 Pulling Llama 3.2 model in Ollama..."
docker exec -it schess_ollama ollama pull llama3.2:3b

# Run migrations
echo "📊 Running database migrations..."
docker-compose exec -T backend python manage.py migrate

# Create superuser (interactive)
echo "👤 Creating superuser account..."
docker-compose exec backend python manage.py createsuperuser

# Collect static files
echo "📦 Collecting static files..."
docker-compose exec -T backend python manage.py collectstatic --noinput

echo ""
echo "✅ Setup complete!"
echo ""
echo "📌 Services:"
echo "   - Backend API: http://localhost:8000"
echo "   - Admin Panel: http://localhost:8000/admin"
echo "   - PostgreSQL: localhost:5432"
echo "   - Redis: localhost:6379"
echo "   - Ollama: http://localhost:11434"
echo ""
echo "🔧 Useful commands:"
echo "   - View logs: docker-compose logs -f"
echo "   - Stop services: docker-compose down"
echo "   - Restart services: docker-compose restart"
echo "   - Shell: docker-compose exec backend python manage.py shell"
echo ""
echo "📚 Next steps:"
echo "   1. Access admin panel and create some test data"
echo "   2. Test API endpoints using the documentation"
echo "   3. Configure your frontend to connect to http://localhost:8000"
echo ""
