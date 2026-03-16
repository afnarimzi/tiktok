# TikTok Analytics Dashboard - Backend

Enterprise-grade FastAPI backend for TikTok analytics and business intelligence.

## 🚀 Features

### Core Functionality
- **Authentication & Authorization**: JWT-based auth with role-based access control (Admin, Analyst, Viewer)
- **Data Scraping**: Automated TikTok data collection using Scrape Creators API
- **Analytics Engine**: Advanced analytics with engagement trends, best posting times, keyword analysis
- **Export System**: CSV and PDF export functionality
- **Rate Limiting**: API rate limiting for security and performance
- **Audit Logging**: Comprehensive audit trail for all user actions
- **Scheduled Jobs**: Automated weekly data scraping

### API Endpoints

#### Authentication
- `POST /auth/login` - User login
- `POST /auth/refresh` - Refresh JWT token
- `GET /auth/me` - Get current user info

#### Dashboard Data
- `GET /api/overview` - Overview dashboard data
- `GET /api/gallery` - Gallery with pagination and filtering
- `GET /api/analysis` - Analysis dashboard with heatmaps and trends
- `GET /api/analysis/best-time` - Best posting time recommendations
- `GET /api/text-intelligence` - Text analysis and keyword extraction

#### Admin Routes (Admin Only)
- `GET /api/admin/users` - List all users
- `GET /api/admin/audit-logs` - View audit logs
- `GET /api/admin/system-stats` - System statistics
- `GET /api/admin/scheduler/status` - Scheduler status
- `POST /api/admin/scheduler/trigger` - Trigger manual scrape

#### Export Routes (Analyst+ Only)
- `GET /api/export/videos/csv` - Export videos as CSV
- `GET /api/export/profiles/csv` - Export profiles as CSV
- `GET /api/export/analytics/pdf` - Export analytics report as PDF

#### Health Check
- `GET /health` - System health check

## 🛠️ Setup

### Prerequisites
- Python 3.8+
- SQLite (included)
- Scrape Creators API key

### Installation

1. **Install dependencies**:
```bash
cd backend
pip install -r requirements.txt
```

2. **Environment setup**:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Environment variables**:
```env
# API Configuration
SECRET_KEY=your-secret-key-change-this
ACCESS_TOKEN_EXPIRE_MINUTES=60
CORS_ORIGIN=http://localhost:5173

# Scrape Creators API
SCRAPE_CREATORS_API_KEY=your_api_key_here

# Scheduler
SCHEDULER_ENABLED=true

# Database (SQLite - no config needed)
# Logs directory will be created automatically
```

4. **Test the backend**:
```bash
python test_backend.py
```

5. **Start the server**:
```bash
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 👥 Demo Users

The system creates demo users automatically:

| Email | Password | Role | Access |
|-------|----------|------|--------|
| admin@demo.com | Demo@1234 | admin | Full access |
| analyst@demo.com | Demo@1234 | analyst | Analytics + Export |
| viewer@demo.com | Demo@1234 | viewer | View only |

## 📊 Database Schema

### Core Tables
- **users** - User accounts with roles
- **profiles** - TikTok creator profiles
- **transcripts** - Video transcripts with engagement data
- **trending_hashtags** - Trending hashtag data
- **trending_songs** - Popular music tracks
- **scrape_jobs** - Scraping operation tracking
- **audit_logs** - System audit trail

## 🔄 Automated Scraping

The system automatically scrapes TikTok data weekly:

- **Schedule**: Every Monday at 6:00 AM UTC
- **Data Sources**: Popular videos, hashtags, creators, music
- **Credit Management**: Monitors API credit usage
- **Error Handling**: Comprehensive error logging and recovery

### Manual Scraping
Admins can trigger manual scrapes via:
- API: `POST /api/admin/scheduler/trigger`
- Or run directly: `python scraper.py`

## 📈 Analytics Features

### Best Posting Times
- 7x24 heatmap matrix showing optimal posting times
- Based on historical view data
- Recommendations for top 3 time slots

### Text Intelligence
- Keyword extraction with frequency analysis
- Bigram analysis for phrase trends
- Basic sentiment analysis
- Word cloud data generation

### Engagement Analysis
- Engagement rate calculations
- Creator leaderboards
- Trend analysis over time
- Content performance metrics

## 📤 Export System

### CSV Exports
- **Videos**: Complete transcript and engagement data
- **Profiles**: Creator profile information
- **Hashtags**: Trending hashtag statistics

### PDF Reports
- Executive summary with key metrics
- Top hashtags and creators
- Engagement analysis
- Professional formatting with charts

## 🔒 Security Features

### Authentication
- JWT tokens with configurable expiration
- Password hashing with bcrypt
- Role-based access control

### Rate Limiting
- API endpoint rate limiting
- Different limits for different endpoint types
- Protection against abuse

### Audit Logging
- All user actions logged
- Database and file logging
- IP address tracking
- Searchable audit trail

## 🏗️ Architecture

### Core Components
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Database ORM
- **APScheduler**: Background job scheduling
- **JWT**: Token-based authentication
- **Pandas**: Data processing for exports
- **ReportLab**: PDF generation

### Design Patterns
- **Repository Pattern**: Database access abstraction
- **Factory Pattern**: Analytics and export engines
- **Middleware Pattern**: Request logging and rate limiting
- **Observer Pattern**: Audit logging system

## 🧪 Testing

Run the test suite:
```bash
python test_backend.py
```

This tests:
- Module imports
- Database connectivity
- Analytics engine
- FastAPI app creation

## 📝 Logging

### Structured Logging
- JSON formatted logs
- Automatic log rotation (10MB files, 5 backups)
- Multiple log levels (INFO, ERROR, DEBUG)

### Log Types
- **API Requests**: All HTTP requests with timing
- **Authentication**: Login attempts and token operations
- **Scraping**: Data collection operations
- **Exports**: Data export activities
- **Audit**: User actions and system events

### Log Location
- **File**: `logs/app.log`
- **Console**: Development output
- **Database**: Audit logs in `audit_logs` table

## 🔧 Configuration

### Rate Limiting
Adjust limits in `main.py`:
```python
@limiter.limit("30/minute")  # 30 requests per minute
```

### Scheduler
Configure in `scheduler.py`:
```python
# Weekly scraping schedule
trigger=CronTrigger(
    day_of_week='mon',  # Monday
    hour=6,             # 6 AM
    minute=0,           # :00
    timezone='UTC'
)
```

### Database
SQLite database files:
- **Main**: `data/tiktok.db`
- **Backup**: `backend/data/tiktok.db`

## 🚀 Production Deployment

### Environment Setup
1. Set strong `SECRET_KEY`
2. Configure proper `CORS_ORIGIN`
3. Set up SSL/TLS certificates
4. Configure reverse proxy (nginx)
5. Set up monitoring and alerting

### Performance Optimization
- Enable database connection pooling
- Configure appropriate rate limits
- Set up caching for frequently accessed data
- Monitor memory usage for large exports

### Security Checklist
- [ ] Strong secret keys
- [ ] HTTPS enabled
- [ ] Rate limiting configured
- [ ] Audit logging enabled
- [ ] Regular security updates
- [ ] Database backups configured

## 📞 Support

For issues or questions:
1. Check the logs in `logs/app.log`
2. Verify environment variables
3. Test with `python test_backend.py`
4. Check API documentation at `/docs`

## 🔄 Updates

The backend is designed for easy updates:
- Database migrations handled automatically
- Backward compatible API changes
- Comprehensive logging for debugging
- Modular architecture for feature additions