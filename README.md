# TikTok Analytics Dashboard

Enterprise-grade TikTok analytics platform with real data scraping, comprehensive business intelligence, and automated insights.


## 📁 Project Structure

```
tiktok-dashboard/
├── backend/                    # FastAPI Backend
│   ├── main.py                # FastAPI app entry point
│   ├── start_server.py        # Server startup script
│   ├── auth.py                # JWT authentication & roles
│   ├── scraper.py             # ScrapeCreators API integration
│   ├── scheduler.py           # Automated scraping scheduler
│   ├── database.py            # SQLAlchemy engine & session
│   ├── models.py              # Database table models
│   ├── image_cache.py         # Local image caching system
│   ├── analysis.py            # Analytics computations
│   ├── export.py              # CSV/PDF export functionality
│   ├── logger.py              # Structured logging
│   ├── test_api.py            # API testing utilities
│   ├── requirements.txt       # Python dependencies
│   ├── .env                   # Environment variables (excluded)
│   ├── data/                  # SQLite database (excluded)
│   ├── static/images/         # Cached images (excluded)
│   ├── logs/                  # Application logs (excluded)
│   └── venv/                  # Python virtual environment (excluded)
├── frontend/                  # React Frontend
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/       # Layout components
│   │   │   └── ui/           # UI components (CreatorCard, VideoCard, etc.)
│   │   ├── context/          # React contexts (Auth, Theme)
│   │   ├── hooks/            # Custom hooks (useApi, useAuth)
│   │   ├── pages/            # Dashboard pages (Overview, Gallery, Analysis)
│   │   ├── utils/            # Utility functions
│   │   └── mock/             # Mock data files
│   ├── package.json          # Node dependencies
│   ├── vite.config.js        # Vite configuration
│   └── tailwind.config.js    # TailwindCSS config
└── README.md                 # Project documentation
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8+
- Node.js 16+
- ScrapeCreators API key

### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Add your ScrapeCreators API key to .env

# Start server
python3 start_server.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 🔐 Authentication

**Demo Users:**
- **Admin**: admin@demo.com / Demo@1234
- **Analyst**: analyst@demo.com / Demo@1234  
- **Viewer**: viewer@demo.com / Demo@1234

## 📱 API Endpoints

- **Dashboard**: http://localhost:5174
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Key API Routes
- `POST /auth/login` - User authentication
- `GET /api/overview` - Dashboard overview data
- `GET /api/gallery` - Creator profiles and videos
- `GET /api/text-intelligence` - Keyword and sentiment analysis
- `GET /api/analysis` - Advanced analytics and trends
- `GET /api/export/*` - CSV/PDF export endpoints

