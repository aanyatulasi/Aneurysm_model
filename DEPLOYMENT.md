# Deployment Guide

This guide provides instructions for deploying the Aneurysm Detection System in different environments.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Production Deployment](#production-deployment)
- [Environment Variables](#environment-variables)
- [Scaling](#scaling)
- [Monitoring](#monitoring)
- [Backup and Recovery](#backup-and-recovery)

## Prerequisites

Before deployment, ensure you have the following installed:
- Docker (for containerized deployment)
- Docker Compose (for multi-container setup)
- Python 3.8+ (for local development)
- Git (for version control)

## Local Development

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/aneurysm-detection.git
cd aneurysm-detection/aneurysm_detection_app
```

### 2. Set Up Virtual Environment

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Run the Application

```bash
# Navigate to the app directory
cd app

# Start the FastAPI server
uvicorn main:app --reload
```

The application will be available at `http://localhost:8000`

## Docker Deployment

### 1. Build and Run with Docker Compose

```bash
# From the project root directory
docker-compose up -d --build
```

### 2. Access the Application

- Web Interface: `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`

### 3. Stop the Application

```bash
docker-compose down
```

## Production Deployment

### 1. Environment Configuration

Create a `.env` file in the project root with your production settings:

```env
ENVIRONMENT=production
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=.yourdomain.com,localhost,127.0.0.1
```

### 2. Using Docker in Production

```bash
# Build the production image
docker build -t aneurysm-detection:prod .

# Run the container
docker run -d \
  --name aneurysm-detection \
  -p 8000:8000 \
  --restart unless-stopped \
  -v ./uploads:/app/app/uploads \
  -v ./results:/app/app/results \
  --env-file .env \
  aneurysm-detection:prod
```

### 3. Using a Reverse Proxy (Nginx)

Create an Nginx configuration file at `/etc/nginx/sites-available/aneurysm`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Increase file upload size limit (adjust as needed)
    client_max_body_size 100M;
}
```

Enable the site and restart Nginx:

```bash
sudo ln -s /etc/nginx/sites-available/aneurysm /etc/nginx/sites-enabled/
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `ENVIRONMENT` | `development` | Application environment (development/production) |
| `SECRET_KEY` | `your-secret-key` | Secret key for session encryption |
| `DEBUG` | `True` in development | Enable/disable debug mode |
| `ALLOWED_HOSTS` | `*` in development | Comma-separated list of allowed hosts |
| `UPLOAD_DIR` | `app/uploads` | Directory for uploaded files |
| `RESULTS_DIR` | `app/results` | Directory for processing results |

## Scaling

### Horizontal Scaling

For high availability, you can run multiple instances behind a load balancer:

1. Set up a load balancer (e.g., AWS ALB, Nginx)
2. Deploy multiple instances of the application
3. Configure the load balancer to distribute traffic

### Database Scaling (if using PostgreSQL)

1. Set up PostgreSQL with read replicas
2. Configure connection pooling (e.g., PgBouncer)
3. Consider using a managed database service (e.g., AWS RDS, Google Cloud SQL)

## Monitoring

### Logging

Application logs are output to stdout/stderr. In production, consider:

1. Configuring Docker to forward logs to a centralized logging system
2. Using a log management service (e.g., ELK Stack, Datadog, Splunk)

### Health Checks

The application includes a health check endpoint:

```
GET /health
```

### Metrics

For production monitoring, consider adding:

- Prometheus for metrics collection
- Grafana for visualization
- Sentry for error tracking

## Backup and Recovery

### Data Backup

1. **Uploads Directory**: Regularly back up the `app/uploads` directory
2. **Results Directory**: Back up the `app/results` directory
3. **Database**: If using PostgreSQL, set up regular database backups

### Recovery

1. **Application Failure**:
   - Check container logs: `docker logs aneurysm-detection`
   - Restart the container: `docker restart aneurysm-detection`

2. **Data Recovery**:
   - Restore from the most recent backup
   - Verify data integrity
   - Test the application

## Security Considerations

1. **HTTPS**: Always use HTTPS in production
2. **Authentication**: Implement proper user authentication
3. **Input Validation**: The application includes basic input validation
4. **Dependencies**: Regularly update dependencies for security patches

## Troubleshooting

### Common Issues

1. **Port Conflicts**: Ensure port 8000 is available or change the port in `docker-compose.yml`
2. **Permission Issues**: Ensure the Docker user has write permissions to mounted volumes
3. **Memory Issues**: If processing large files, increase the container memory limit

### Getting Help

If you encounter issues:
1. Check the application logs
2. Review the documentation
3. Open an issue on GitHub
4. Contact support@aneurysmdetect.com
