# Stock Scanner - Setup Guide

This guide will help you get the Stock Scanner application running locally using Docker.

## Prerequisites

- Docker and Docker Compose installed on your system
- API keys for Tiingo and/or Finnhub (free tiers available)
- Git

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd stockscanner
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API keys:
   ```env
   TIINGO_API_KEY=your_tiingo_api_key
   FINNHUB_API_KEY=your_finnhub_api_key
   ```

3. **Start the application**
   ```bash
   docker-compose up -d
   ```

4. **Initialize the database**
   ```bash
   # Run database migrations
   docker-compose exec backend flask db upgrade
   
   # Create initial data (optional)
   docker-compose exec backend python -c "
   from backend.app import create_app, db
   from backend.app.models.user import User
   app = create_app()
   with app.app_context():
       # Create a test user
       user = User(email='test@example.com', first_name='Test', last_name='User')
       user.set_password('password')
       db.session.add(user)
       db.session.commit()
       print('Test user created: test@example.com / password')
   "
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - Database: localhost:5432 (postgres/password)

## Development Workflow

### Running Services

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild and start specific service
docker-compose up -d --build backend
```

### Database Management

```bash
# Create new migration
docker-compose exec backend flask db migrate -m "Description of changes"

# Apply migrations
docker-compose exec backend flask db upgrade

# Access database directly
docker-compose exec postgres psql -U postgres -d stockscanner
```

### Worker Management

```bash
# View worker logs
docker-compose logs -f worker

# Restart worker
docker-compose restart worker
```

## API Keys Setup

### Tiingo (Recommended)
1. Sign up at https://www.tiingo.com/
2. Get your free API key (1,000 requests/day, 50/hour)
3. Add to `.env` file

### Finnhub (Alternative)
1. Sign up at https://finnhub.io/
2. Get your free API key
3. Add to `.env` file

## Architecture Overview

### Services

- **Frontend**: React + Vite + TypeScript (port 3000)
- **Backend**: Flask API (port 5000)
- **Worker**: Background data processing
- **Database**: PostgreSQL (port 5432)
- **Cache**: Redis (port 6379)

### Key Features

- Real-time stock data ingestion
- Technical indicator calculations
- Rule-based stock scanning
- Alert system
- User authentication
- Watchlist management

## Troubleshooting

### Common Issues

1. **Database connection errors**
   - Ensure PostgreSQL is running: `docker-compose ps postgres`
   - Check database logs: `docker-compose logs postgres`

2. **API rate limits**
   - Check your API key quotas
   - Worker will automatically retry failed requests

3. **Frontend not loading**
   - Ensure backend is running first
   - Check network connectivity between containers

4. **Worker not processing data**
   - Check worker logs: `docker-compose logs worker`
   - Verify API keys are correctly set

### Logs

```bash
# View all service logs
docker-compose logs

# Follow logs for specific service
docker-compose logs -f backend
docker-compose logs -f worker
docker-compose logs -f frontend
```

### Database Access

```bash
# Connect to database
docker-compose exec postgres psql -U postgres -d stockscanner

# Common queries
\dt  # List tables
SELECT * FROM users LIMIT 5;  # View users
SELECT * FROM symbols LIMIT 5;  # View symbols
SELECT * FROM scan_runs ORDER BY started_at DESC LIMIT 5;  # View scan runs
```

## Production Deployment

For production deployment, consider:

1. **Environment variables**: Use proper secret management
2. **Database**: Use managed PostgreSQL service
3. **Scaling**: Configure multiple worker instances
4. **Monitoring**: Add logging and monitoring
5. **Security**: Enable HTTPS and secure headers

## Contributing

1. Create feature branches
2. Test changes with Docker Compose
3. Update documentation
4. Submit pull requests

## Support

- Check logs for error messages
- Review API documentation for data providers
- Ensure all environment variables are set correctly
- Verify Docker and Docker Compose versions
