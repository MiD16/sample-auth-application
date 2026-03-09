# Production-Ready Authentication Architecture

This project demonstrates a production-ready authentication architecture, similar to systems I've contributed to. It showcases enterprise-grade patterns for secure user management and scalable infrastructure design.

## 🏗️ Architecture Overview

Built with Django 5.2 and Django REST Framework, this backend implements a robust authentication system with multi-identifier support, JWT token management with Redis-based blacklisting, and SQLite database integration.

## 🔐 Authentication System

### Multi-Identifier Authentication
- **Flexible Login**: Users can authenticate using phone number, email, or username
- **Custom User Model**: Extends `AbstractBaseUser` with phone/email/username fields
- **Legacy Support**: Automatic migration from bcrypt to Django's default hashing
- **Security**: Timing attack mitigation and case-insensitive lookups

### JWT Token Management
- **Access Tokens**: 1-day lifetime for API access
- **Refresh Tokens**: 90-day lifetime for extended sessions
- **Redis Blacklist**: Instant token revocation without database hits
- **Secure Configuration**: HTTPS-only cookies in production, CSRF protection

### Permission System
- **Role-Based Access**: Django groups and permissions integration
- **Staff/Superuser**: Administrative access controls
- **Soft Deletion**: User deactivation instead of permanent deletion

## 🚀 Production Features

### Security Configuration
- **Environment-Based Settings**: Development vs production configuration
- **CORS Management**: Configurable origin allowlist for different environments
- **SSL/TLS**: Secure proxy headers and HTTPS enforcement
- **Session Security**: Secure cookies and proper session handling

### Caching Strategy
- **Redis Integration**: Session storage, application caching, and JWT token blacklisting
- **Connection Pooling**: Optimized database connection management

### File Storage
- **Static File Handling**: WhiteNoise for efficient static file serving

## 🛠️ Technology Stack

### Core Framework
- **Django 5.2**: Web framework with extensive feature set
- **Django REST Framework**: API development with serialization and permissions
- **SQLite**: Default database for development and small-scale deployments
- **Redis**: Caching, sessions, and token blacklisting

### Additional Technologies
- **Docker**: Containerized deployment

## 📁 Project Structure

```
sample-auth-application/
├── core/                    # Core application with user management
│   ├── models/             # Custom user model and managers
│   ├── backends.py         # Authentication backends
│   ├── permissions/        # Permission classes
│   └── serializers/        # API serializers
├── sample_project/         # Django project configuration
│   ├── settings.py        # Comprehensive settings
│   ├── urls.py           # URL routing
│   └── asgi.py           # ASGI configuration for WebSockets
└── storage/               # Custom storage backends
```

## 🔧 Configuration

### Environment Variables
```bash
# Core Settings
DEBUG=False
SECRET_KEY=your-secret-key
HOST=your-domain.com

# Database
# No configuration needed - uses SQLite by default

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=1
```

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose
- Redis 6+
- Python 3.14+

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd sample-auth-application
```

2. **Environment Setup**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Docker Deployment**
```bash
docker-compose up -d
```

4. **Database Migration**
```bash
docker-compose exec web python manage.py migrate
```

5. **Create Superuser**
```bash
docker-compose exec web python manage.py createsuperuser
```

## 📈 Key Features Demonstrated

### Authentication Patterns
- Multi-identifier login system
- JWT token lifecycle management
- Secure password handling with legacy support
- Role-based permission system

### Production Patterns
- Environment-based configuration
- Database connection pooling
- Caching strategies
- Security hardening

## 🤝 Contributing

This project serves as a reference implementation for production-ready Django applications. The patterns and practices demonstrated here are based on real-world experience in building scalable, secure backend systems.

## 📄 License

This project is provided as a reference implementation and educational resource.

---

**Note**: This architecture demonstrates enterprise-grade patterns similar to those used in production systems I've contributed to, focusing on security, scalability, and maintainability.
