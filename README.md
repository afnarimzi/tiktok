# TikTok Enterprise Analytics Dashboard

A business enterprise-grade TikTok analytics dashboard that scrapes TikTok trending data using the Scrape Creators API, stores it in a structured local database, and presents deep insights across multiple pages.

## 🏗️ Architecture

```
tiktok-dashboard/
├── backend/                 # Python FastAPI Backend
│   ├── main.py             # FastAPI app entry point
│   ├── auth.py             # JWT authentication & roles
│   ├── scraper.py          # Scrape Creators API integration
│   ├── scheduler.py        # APScheduler for automated scraping
│   ├── database.py         # SQLAlchemy engine & session
│   ├── models.py           # Database table models
│   ├── image_cache.py      # Local image caching system
│   ├── analysis.py         # Analytics computations
│   ├── export.py           # CSV, Excel, PDF exports
│   ├── logger.py           # Structured logging
│   ├── seed_mock.py        # Offline mock data seeder
│   ├── data/
│   │   └── tiktok.db       # SQLite database
│   └── static/
│       └── images/         # Cached thumbnails & avatars
└── frontend/               # React + Vue Frontend (Coming Soon)
```

## 🚀 Quick Start

### Backend Setup

1. **Install Dependencies**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Seed Mock Data**
```bash
python seed_mock.py
```

3. **Start Backend Server**
```bash
uvicorn main:app --reload
```

4. **Access API Documentation**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## 🔑 Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@demo.com | Demo@1234 |
| Analyst | analyst@demo.com | Demo@1234 |
| Viewer | viewer@demo.com | Demo@1234 |

## 📊 Database Schema

### Core Tables
- **users**: Authentication & role management
- **profiles**: TikTok creator profiles
- **transcripts**: Video transcripts with engagement data
- **trending_hashtags**: Popular hashtags with usage stats
- **trending_songs**: Trending music tracks
- **scrape_jobs**: API scraping job tracking
- **audit_logs**: System activity logging

## 🔧 Tech Stack

### Backend
- **FastAPI**: Modern Python web framework
- **SQLAlchemy**: Database ORM
- **SQLite**: Local database
- **JWT**: Authentication tokens
- **APScheduler**: Automated job scheduling
- **httpx**: Async HTTP client
- **Pandas**: Data export functionality

### Frontend (Coming Soon)
- **React**: Main dashboard pages
- **Vue 3**: Text Intelligence micro-frontend
- **Vite**: Build tool
- **Tailwind CSS**: Styling with dark/light mode
- **Recharts**: Data visualization

## 📈 API Endpoints

### Authentication
- `POST /auth/login` - User login
- `POST /auth/refresh` - Token refresh
- `GET /auth/me` - Current user info

### Dashboard Data
- `GET /api/overview` - Dashboard overview
- `GET /api/gallery` - Creators & videos gallery
- `GET /api/text-intelligence` - Keyword analysis
- `GET /api/analysis` - Advanced analytics
- `GET /api/analysis/best-time` - Optimal posting times

### Admin Routes
- `GET /api/admin/users` - User management
- `GET /api/admin/logs` - System logs
- `GET /api/admin/scheduler/status` - Scraper status
- `POST /api/admin/scheduler/trigger` - Manual scrape

## 🌱 Mock Data

The `seed_mock.py` script creates realistic development data:
- **15 creator profiles** with realistic follower counts
- **127 video transcripts** with weighted posting patterns
- **41 trending hashtags** with usage statistics
- **12 trending songs** with popularity metrics
- **Realistic engagement patterns** for heatmap visualization

## 🔄 Current Status: Sync Point 1 ✅

**Completed Backend Components:**
- ✅ Database models & SQLAlchemy setup
- ✅ JWT authentication with role-based access
- ✅ Scrape Creators API integration
- ✅ Comprehensive mock data seeder
- ✅ Image caching system
- ✅ Automated scheduling system
- ✅ Analytics engine foundation
- ✅ Export system framework
- ✅ Structured logging
- ✅ Health monitoring

**Next Phase:**
- Frontend development (React + Vue)
- Advanced analytics implementation
- Real API integration testing
- Export functionality completion

## 🚨 Important Notes

- **Mock Data**: Currently uses offline mock data for development
- **API Key**: Set `SCRAPE_CREATORS_API_KEY` in `.env` for real scraping
- **Credits**: Real API calls consume credits - test with mock data first
- **Scheduler**: Runs weekly scrapes every Monday at 6:00 AM UTC

## 🤝 Development Workflow

This project follows a collaborative development approach:
- **Person A**: Backend (Python, FastAPI, Data, Analysis)
- **Person B**: Frontend (React, Vue, UI/UX, Charts)

**Sync Points**: Regular integration points where both developers merge their work and test the complete system together.

---

**Ready for frontend integration!** 🎉