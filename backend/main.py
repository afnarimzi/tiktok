"""
FastAPI Main Application
TikTok Enterprise Analytics Dashboard Backend
"""
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Import our modules
from database import get_db, create_tables
from models import User, Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob, AuditLog
from auth import (
    AuthManager, LoginRequest, LoginResponse, UserResponse,
    get_current_user, get_admin_user, get_analyst_or_admin, get_any_authenticated_user,
    create_demo_users
)
from logger import logger, log_api_request, log_auth_event
from scheduler import start_scheduler, stop_scheduler, get_scheduler_status, trigger_manual_scrape

load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="TikTok Analytics Dashboard API",
    description="Enterprise-grade TikTok analytics and business intelligence",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("CORS_ORIGIN", "http://localhost:5173")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for images
app.mount("/static", StaticFiles(directory="static"), name="static")

# Middleware for request logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    response = await call_next(request)
    
    duration = time.time() - start_time
    
    # Log API request
    log_api_request(
        method=request.method,
        path=str(request.url.path),
        ip_address=request.client.host if request.client else None,
        duration=duration,
        status_code=response.status_code
    )
    
    return response

# Global exception handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": "not found",
            "path": str(request.url.path),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(422)
async def validation_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=422,
        content={
            "error": "validation error",
            "details": str(exc),
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal server error",
            "request_id": f"req_{int(time.time())}",
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# ==================== STARTUP EVENTS ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database and create demo users"""
    logger.info("Starting TikTok Analytics Dashboard API")
    
    # Create database tables
    create_tables()
    
    # Create demo users
    db = next(get_db())
    create_demo_users(db)
    db.close()
    
    # Start scheduler
    start_scheduler()
    
    logger.info("✅ API startup complete")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    stop_scheduler()
    logger.info("API shutdown complete")

# ==================== HEALTH CHECK ====================

@app.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """Public health check endpoint"""
    try:
        # Check database connection
        db.execute("SELECT 1")
        
        # Get record counts
        profile_count = db.query(Profile).count()
        transcript_count = db.query(Transcript).count()
        hashtag_count = db.query(TrendingHashtag).count()
        
        # Get last scrape info
        last_scrape = db.query(ScrapeJob).order_by(ScrapeJob.completed_at.desc()).first()
        
        # Get scheduler status
        scheduler_status = get_scheduler_status()
        
        return {
            "status": "healthy",
            "database": "connected",
            "db_record_counts": {
                "profiles": profile_count,
                "transcripts": transcript_count,
                "hashtags": hashtag_count
            },
            "images_cached": 0,  # Will be updated when image cache is integrated
            "last_scrape": last_scrape.completed_at.isoformat() if last_scrape and last_scrape.completed_at else None,
            "credits_remaining": "N/A",  # Will be updated when scraper is integrated
            "scheduler_status": scheduler_status.get("running", False),
            "version": "1.0.0",
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )

# ==================== AUTHENTICATION ROUTES ====================

@app.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest, db: Session = Depends(get_db)):
    """User login endpoint"""
    user = AuthManager.authenticate_user(db, login_data.email, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = AuthManager.create_access_token(
        data={"sub": user.email, "role": user.role}
    )
    
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user={
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        }
    )

@app.post("/auth/refresh")
async def refresh_token(current_user: User = Depends(get_current_user)):
    """Refresh JWT token"""
    access_token = AuthManager.create_access_token(
        data={"sub": current_user.email, "role": current_user.role}
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )

# ==================== ADMIN ROUTES ====================

@app.get("/api/admin/users")
async def get_all_users(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    users = db.query(User).all()
    return [
        {
            "id": user.id,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active,
            "created_at": user.created_at.isoformat(),
            "last_login": user.last_login.isoformat() if user.last_login else None
        }
        for user in users
    ]

@app.get("/api/admin/scheduler/status")
async def get_scheduler_status_endpoint(
    current_user: User = Depends(get_admin_user)
):
    """Get scheduler status (admin only)"""
    return get_scheduler_status()

@app.post("/api/admin/scheduler/trigger")
async def trigger_manual_scrape_endpoint(
    current_user: User = Depends(get_admin_user)
):
    """Trigger manual scrape (admin only)"""
    return trigger_manual_scrape()

@app.get("/api/admin/scheduler/status")
async def get_scheduler_status_endpoint(
    current_user: User = Depends(get_admin_user)
):
    """Get scheduler status (admin only)"""
    return get_scheduler_status()

@app.post("/api/admin/scheduler/trigger")
async def trigger_manual_scrape_endpoint(
    current_user: User = Depends(get_admin_user)
):
    """Trigger manual scrape (admin only)"""
    return trigger_manual_scrape()

# ==================== DASHBOARD DATA ROUTES ====================

@app.get("/api/overview")
async def get_overview_data(
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Get overview dashboard data"""
    try:
        # Get weekly summary from analytics
        summary = get_weekly_summary()
        
        # Get top hashtags
        top_hashtags = db.query(TrendingHashtag).order_by(
            TrendingHashtag.video_count.desc()
        ).limit(10).all()
        
        # Get trending songs
        trending_songs = db.query(TrendingSong).order_by(
            TrendingSong.usage_count.desc()
        ).limit(10).all()
        
        return {
            "summary": {
                "total_transcripts": summary['total_transcripts'],
                "total_profiles": summary['total_profiles'],
                "avg_engagement_rate": summary['avg_engagement_rate'],
                "best_post_hour": summary['best_post_hour']
            },
            "top_hashtags": [
                {
                    "hashtag": hashtag.hashtag,
                    "video_count": hashtag.video_count,
                    "view_count": hashtag.view_count
                }
                for hashtag in top_hashtags
            ],
            "trending_songs": [
                {
                    "title": song.title,
                    "artist": song.artist,
                    "usage_count": song.usage_count
                }
                for song in trending_songs
            ],
            "engagement_trends": [],  # Will be populated by analysis.py
            "last_updated": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Overview data error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch overview data")

@app.get("/api/gallery")
async def get_gallery_data(
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db),
    page: int = 1,
    per_page: int = 20,
    filter_handle: Optional[str] = None,
    sort_by: str = "scraped_at"
):
    """Get gallery data with pagination and filtering"""
    try:
        # Profiles query
        profiles_query = db.query(Profile)
        if filter_handle:
            profiles_query = profiles_query.filter(Profile.handle.contains(filter_handle))
        
        # Sorting
        if sort_by == "followers":
            profiles_query = profiles_query.order_by(Profile.follower_count.desc())
        else:
            profiles_query = profiles_query.order_by(Profile.scraped_at.desc())
        
        # Pagination
        offset = (page - 1) * per_page
        profiles = profiles_query.offset(offset).limit(per_page).all()
        total_profiles = profiles_query.count()
        
        # Transcripts query
        transcripts_query = db.query(Transcript)
        if filter_handle:
            transcripts_query = transcripts_query.filter(Transcript.author_handle.contains(filter_handle))
        
        if sort_by == "engagement":
            transcripts_query = transcripts_query.order_by(Transcript.engagement_rate.desc())
        elif sort_by == "views":
            transcripts_query = transcripts_query.order_by(Transcript.views.desc())
        else:
            transcripts_query = transcripts_query.order_by(Transcript.scraped_at.desc())
        
        transcripts = transcripts_query.offset(offset).limit(per_page).all()
        total_transcripts = transcripts_query.count()
        
        return {
            "profiles": [
                {
                    "id": profile.id,
                    "handle": profile.handle,
                    "display_name": profile.display_name,
                    "follower_count": profile.follower_count,
                    "video_count": profile.video_count,
                    "verified": profile.verified,
                    "avatar_local_path": profile.avatar_local_path,
                    "bio": profile.bio
                }
                for profile in profiles
            ],
            "transcripts": [
                {
                    "id": transcript.id,
                    "video_id": transcript.video_id,
                    "author_handle": transcript.author_handle,
                    "description": transcript.description,
                    "transcript_preview": transcript.transcript_text[:100] + "..." if transcript.transcript_text else "",
                    "word_count": transcript.word_count,
                    "likes": transcript.likes,
                    "views": transcript.views,
                    "engagement_rate": transcript.engagement_rate,
                    "posted_at": transcript.posted_at.isoformat() if transcript.posted_at else None
                }
                for transcript in transcripts
            ],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_profiles": total_profiles,
                "total_transcripts": total_transcripts,
                "total_pages_profiles": (total_profiles + per_page - 1) // per_page,
                "total_pages_transcripts": (total_transcripts + per_page - 1) // per_page
            }
        }
    except Exception as e:
        logger.error(f"Gallery data error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch gallery data")

# ==================== PLACEHOLDER ROUTES ====================
# These will be implemented in the next steps

@app.get("/api/text-intelligence")
async def get_text_intelligence(
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Text intelligence data - basic implementation"""
    try:
        # Get basic keyword data from transcripts
        transcripts = db.query(Transcript).filter(
            Transcript.transcript_text.isnot(None)
        ).limit(100).all()
        
        # Simple keyword extraction
        all_words = []
        for t in transcripts:
            if t.transcript_text:
                words = t.transcript_text.lower().split()
                all_words.extend([w for w in words if len(w) > 3])
        
        from collections import Counter
        word_counts = Counter(all_words)
        
        keywords = [
            {"word": word, "count": count, "percentage": round((count/len(all_words))*100, 2)}
            for word, count in word_counts.most_common(20)
        ]
        
        # Get hashtags
        hashtags = db.query(TrendingHashtag).order_by(
            TrendingHashtag.video_count.desc()
        ).limit(20).all()
        
        hashtag_data = [
            {"hashtag": f"#{h.hashtag}", "video_count": h.video_count, "rank": i+1}
            for i, h in enumerate(hashtags)
        ]
        
        return {
            "keywords": keywords,
            "hashtags": hashtag_data,
            "bigrams": [],
            "word_cloud_data": [{"text": kw["word"], "value": kw["count"]} for kw in keywords]
        }
    except Exception as e:
        logger.error(f"Text intelligence error: {e}")
        return {"keywords": [], "hashtags": [], "bigrams": [], "word_cloud_data": []}

@app.get("/api/analysis")
async def get_analysis_data(
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Analysis dashboard data - basic implementation"""
    try:
        # Simple heatmap - 7x24 matrix with mock data for now
        heatmap = [[0 for _ in range(24)] for _ in range(7)]
        
        # Get basic engagement trends
        transcripts = db.query(Transcript).filter(
            Transcript.posted_at.isnot(None)
        ).order_by(Transcript.posted_at.desc()).limit(50).all()
        
        # Group by date for trends
        from collections import defaultdict
        daily_data = defaultdict(list)
        for t in transcripts:
            if t.posted_at:
                date_key = t.posted_at.date().isoformat()
                daily_data[date_key].append(t)
        
        trends = []
        for date_str in sorted(daily_data.keys()):
            day_transcripts = daily_data[date_str]
            avg_engagement = sum(t.engagement_rate for t in day_transcripts) / len(day_transcripts)
            trends.append({
                "date": date_str,
                "avg_engagement_rate": round(avg_engagement, 2),
                "post_count": len(day_transcripts)
            })
        
        # Creator leaderboard
        creators = db.query(Profile).order_by(Profile.follower_count.desc()).limit(10).all()
        leaderboard = [
            {
                "rank": i+1,
                "handle": f"@{c.handle}",
                "display_name": c.display_name,
                "followers": c.follower_count,
                "engagement_rate": 5.2  # Mock data
            }
            for i, c in enumerate(creators)
        ]
        
        return {
            "best_post_heatmap": heatmap,
            "engagement_trends": trends,
            "creator_leaderboard": leaderboard,
            "content_volume_scatter": []
        }
    except Exception as e:
        logger.error(f"Analysis data error: {e}")
        return {
            "best_post_heatmap": [[0 for _ in range(24)] for _ in range(7)],
            "engagement_trends": [],
            "creator_leaderboard": [],
            "content_volume_scatter": []
        }

@app.get("/api/analysis/best-time")
async def get_best_posting_times(
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Get top 3 recommended posting slots - basic implementation"""
    return {
        "recommended_times": [
            {"day": "Wednesday", "hour": "8 PM", "avg_views": 2400000},
            {"day": "Thursday", "hour": "7 PM", "avg_views": 2100000},
            {"day": "Tuesday", "hour": "9 PM", "avg_views": 1900000}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)