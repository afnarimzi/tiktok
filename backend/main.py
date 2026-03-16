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
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Import our modules
from database import get_db, create_tables
from models import User, Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob, AuditLog
from auth import (
    AuthManager, LoginRequest, LoginResponse, UserResponse,
    get_current_user, get_admin_user, get_analyst_or_admin, get_any_authenticated_user,
    create_demo_users
)
from logger import logger, log_api_request, log_auth_event, log_audit_event
from scheduler import start_scheduler, stop_scheduler, get_scheduler_status, trigger_manual_scrape
from analysis import get_analytics_engine
from export import create_exporter

load_dotenv()

# Rate limiting setup
limiter = Limiter(key_func=get_remote_address)

# Create FastAPI app
app = FastAPI(
    title="TikTok Analytics Dashboard API",
    description="Enterprise-grade TikTok analytics and business intelligence",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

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

# Middleware for request logging and audit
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
    logger.error(f"Internal server error: {exc}")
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
@limiter.limit("30/minute")
async def health_check(request: Request, db: Session = Depends(get_db)):
    """Public health check endpoint"""
    try:
        # Check database connection
        from sqlalchemy import text
        db.execute(text("SELECT 1"))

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
@limiter.limit("5/minute")
async def login(request: Request, login_data: LoginRequest, db: Session = Depends(get_db)):
    """User login endpoint"""
    user = AuthManager.authenticate_user(db, login_data.email, login_data.password)

    if not user:
        # Log failed login attempt
        log_audit_event(
            action="login_failed",
            resource=f"email:{login_data.email}",
            ip_address=request.client.host if request.client else None,
            status="failed"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    # Create access token
    access_token = AuthManager.create_access_token(
        data={"sub": user.email, "role": user.role}
    )

    # Log successful login
    log_audit_event(
        action="login_success",
        user_id=user.id,
        resource=f"email:{user.email}",
        ip_address=request.client.host if request.client else None,
        status="success"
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
@limiter.limit("10/minute")
async def refresh_token(request: Request, current_user: User = Depends(get_current_user)):
    """Refresh JWT token"""
    access_token = AuthManager.create_access_token(
        data={"sub": current_user.email, "role": current_user.role}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@app.get("/auth/me", response_model=UserResponse)
@limiter.limit("20/minute")
async def get_current_user_info(request: Request, current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        role=current_user.role,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
        last_login=current_user.last_login
    )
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
@limiter.limit("30/minute")
async def health_check(request: Request, db: Session = Depends(get_db)):
    """Public health check endpoint"""
    try:
        # Check database connection
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        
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
@limiter.limit("10/minute")
async def get_all_users(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get all users (admin only)"""
    log_audit_event(
        action="admin_view_users",
        user_id=current_user.id,
        resource="users_list",
        ip_address=request.client.host if request.client else None
    )
    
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

@app.get("/api/admin/audit-logs")
@limiter.limit("10/minute")
async def get_audit_logs(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
    page: int = 1,
    per_page: int = 50,
    action_filter: Optional[str] = None
):
    """Get audit logs (admin only)"""
    log_audit_event(
        action="admin_view_audit_logs",
        user_id=current_user.id,
        resource="audit_logs",
        ip_address=request.client.host if request.client else None
    )
    
    query = db.query(AuditLog).order_by(AuditLog.timestamp.desc())
    
    if action_filter:
        query = query.filter(AuditLog.action.contains(action_filter))
    
    # Pagination
    offset = (page - 1) * per_page
    logs = query.offset(offset).limit(per_page).all()
    total_logs = query.count()
    
    return {
        "logs": [
            {
                "id": log.id,
                "user_id": log.user_id,
                "action": log.action,
                "resource": log.resource,
                "ip_address": log.ip_address,
                "timestamp": log.timestamp.isoformat(),
                "status": log.status
            }
            for log in logs
        ],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total_logs,
            "total_pages": (total_logs + per_page - 1) // per_page
        }
    }

@app.get("/api/admin/system-stats")
@limiter.limit("10/minute")
async def get_system_stats(
    request: Request,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
):
    """Get system statistics (admin only)"""
    try:
        # Database stats
        total_users = db.query(User).count()
        active_users = db.query(User).filter(User.is_active == True).count()
        total_profiles = db.query(Profile).count()
        total_transcripts = db.query(Transcript).count()
        total_hashtags = db.query(TrendingHashtag).count()
        
        # Recent activity
        recent_logins = db.query(AuditLog).filter(
            AuditLog.action == "login_success",
            AuditLog.timestamp >= datetime.utcnow() - timedelta(days=7)
        ).count()
        
        # Scrape job stats
        total_scrape_jobs = db.query(ScrapeJob).count()
        successful_scrapes = db.query(ScrapeJob).filter(ScrapeJob.status == "completed").count()
        failed_scrapes = db.query(ScrapeJob).filter(ScrapeJob.status == "failed").count()
        
        # Last scrape info
        last_scrape = db.query(ScrapeJob).order_by(ScrapeJob.completed_at.desc()).first()
        
        return {
            "database_stats": {
                "total_users": total_users,
                "active_users": active_users,
                "total_profiles": total_profiles,
                "total_transcripts": total_transcripts,
                "total_hashtags": total_hashtags
            },
            "activity_stats": {
                "recent_logins_7d": recent_logins,
                "total_scrape_jobs": total_scrape_jobs,
                "successful_scrapes": successful_scrapes,
                "failed_scrapes": failed_scrapes
            },
            "last_scrape": {
                "id": last_scrape.id if last_scrape else None,
                "status": last_scrape.status if last_scrape else None,
                "completed_at": last_scrape.completed_at.isoformat() if last_scrape and last_scrape.completed_at else None,
                "records_collected": last_scrape.records_collected if last_scrape else 0,
                "credits_used": last_scrape.credits_used if last_scrape else 0
            },
            "generated_at": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting system stats: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch system statistics")

@app.get("/api/admin/scheduler/status")
@limiter.limit("10/minute")
async def get_scheduler_status_endpoint(
    request: Request,
    current_user: User = Depends(get_admin_user)
):
    """Get scheduler status (admin only)"""
    return get_scheduler_status()

@app.post("/api/admin/scheduler/trigger")
@limiter.limit("3/hour")
async def trigger_manual_scrape_endpoint(
    request: Request,
    current_user: User = Depends(get_admin_user)
):
    """Trigger manual scrape (admin only)"""
    log_audit_event(
        action="admin_trigger_scrape",
        user_id=current_user.id,
        resource="manual_scrape",
        ip_address=request.client.host if request.client else None
    )
    
    return trigger_manual_scrape()

# ==================== DASHBOARD DATA ROUTES ====================

@app.get("/api/overview")
@limiter.limit("30/minute")
async def get_overview_data(
    request: Request,
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Get overview dashboard data"""
    try:
        # Get analytics engine
        analytics = get_analytics_engine(db)
        summary = analytics.get_weekly_summary()
        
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
                "total_videos": summary['total_videos'],
                "total_creators": summary['total_creators'],
                "total_views": summary['total_views'],
                "avg_engagement_rate": summary['avg_engagement_rate'],
                "top_hashtag": summary['top_hashtag'],
                "best_posting_hour": summary['best_posting_hour']
            },
            "top_hashtags": [
                {
                    "hashtag": f"#{hashtag.hashtag}",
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
@limiter.limit("30/minute")
async def get_gallery_data(
    request: Request,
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

# ==================== EXPORT ROUTES ====================

@app.get("/api/export/videos/csv")
@limiter.limit("5/minute")
async def export_videos_csv(
    request: Request,
    current_user: User = Depends(get_analyst_or_admin),
    db: Session = Depends(get_db)
):
    """Export video data as CSV"""
    try:
        exporter = create_exporter(db)
        csv_data = exporter.export_videos_csv()
        
        # Log export activity
        log_audit_event(
            action="export_videos_csv",
            user_id=current_user.id,
            resource="videos_csv",
            ip_address=request.client.host if request.client else None
        )
        
        from fastapi.responses import Response
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=tiktok_videos_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    except Exception as e:
        logger.error(f"CSV export error: {e}")
        raise HTTPException(status_code=500, detail="Failed to export CSV")

@app.get("/api/export/profiles/csv")
@limiter.limit("5/minute")
async def export_profiles_csv(
    request: Request,
    current_user: User = Depends(get_analyst_or_admin),
    db: Session = Depends(get_db)
):
    """Export profile data as CSV"""
    try:
        exporter = create_exporter(db)
        csv_data = exporter.export_profiles_csv()
        
        # Log export activity
        log_audit_event(
            action="export_profiles_csv",
            user_id=current_user.id,
            resource="profiles_csv",
            ip_address=request.client.host if request.client else None
        )
        
        from fastapi.responses import Response
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=tiktok_profiles_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"}
        )
    except Exception as e:
        logger.error(f"CSV export error: {e}")
        raise HTTPException(status_code=500, detail="Failed to export CSV")

@app.get("/api/export/analytics/pdf")
@limiter.limit("3/minute")
async def export_analytics_pdf(
    request: Request,
    current_user: User = Depends(get_analyst_or_admin),
    db: Session = Depends(get_db)
):
    """Export analytics report as PDF"""
    try:
        exporter = create_exporter(db)
        pdf_data = exporter.export_analytics_pdf()
        
        # Log export activity
        log_audit_event(
            action="export_analytics_pdf",
            user_id=current_user.id,
            resource="analytics_pdf",
            ip_address=request.client.host if request.client else None
        )
        
        from fastapi.responses import Response
        return Response(
            content=pdf_data,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=tiktok_analytics_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"}
        )
    except Exception as e:
        logger.error(f"PDF export error: {e}")
        raise HTTPException(status_code=500, detail="Failed to export PDF")

# ==================== TEXT INTELLIGENCE ROUTES ====================

@app.get("/api/text-intelligence")
@limiter.limit("20/minute")
async def get_text_intelligence(
    request: Request,
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Enhanced text intelligence data"""
    try:
        analytics = get_analytics_engine(db)
        
        # Get transcripts for analysis
        transcripts = db.query(Transcript).filter(
            Transcript.transcript_text.isnot(None)
        ).limit(500).all()
        
        # Enhanced keyword extraction
        keywords = analytics.extract_keywords(transcripts)
        
        # Get hashtags with trends
        hashtags = db.query(TrendingHashtag).order_by(
            TrendingHashtag.video_count.desc()
        ).limit(30).all()
        
        hashtag_data = [
            {
                "hashtag": f"#{h.hashtag}",
                "video_count": h.video_count,
                "view_count": h.view_count,
                "rank": i+1,
                "is_trending": h.is_newly_trending
            }
            for i, h in enumerate(hashtags)
        ]
        
        # Generate bigrams
        bigrams = analytics.extract_bigrams(transcripts)
        
        return {
            "keywords": keywords,
            "hashtags": hashtag_data,
            "bigrams": bigrams,
            "word_cloud_data": [{"text": kw["word"], "value": kw["count"]} for kw in keywords[:50]],
            "sentiment_analysis": analytics.analyze_sentiment(transcripts),
            "last_updated": datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Text intelligence error: {e}")
        return {
            "keywords": [],
            "hashtags": [],
            "bigrams": [],
            "word_cloud_data": [],
            "sentiment_analysis": {"positive": 0, "neutral": 0, "negative": 0}
        }

@app.get("/api/analysis")
@limiter.limit("20/minute")
async def get_analysis_data(
    request: Request,
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Analysis dashboard data with enhanced analytics"""
    try:
        # Get analytics engine
        analytics = get_analytics_engine(db)
        
        # Get best posting times heatmap
        heatmap = analytics.get_best_post_times()
        
        # Get engagement trends
        transcripts = db.query(Transcript).filter(
            Transcript.posted_at.isnot(None)
        ).order_by(Transcript.posted_at.desc()).limit(100).all()
        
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
            avg_views = sum(t.views for t in day_transcripts) / len(day_transcripts)
            trends.append({
                "date": date_str,
                "avg_engagement_rate": round(avg_engagement, 2),
                "avg_views": int(avg_views),
                "post_count": len(day_transcripts)
            })
        
        # Creator leaderboard
        creators = db.query(Profile).order_by(Profile.follower_count.desc()).limit(10).all()
        leaderboard = []
        for i, creator in enumerate(creators):
            # Calculate avg engagement for this creator
            creator_transcripts = db.query(Transcript).filter(
                Transcript.author_handle == creator.handle
            ).all()
            avg_engagement = 0.0
            if creator_transcripts:
                avg_engagement = sum(t.engagement_rate for t in creator_transcripts) / len(creator_transcripts)
            
            leaderboard.append({
                "rank": i+1,
                "handle": f"@{creator.handle}",
                "display_name": creator.display_name,
                "followers": creator.follower_count,
                "engagement_rate": round(avg_engagement, 2),
                "video_count": len(creator_transcripts)
            })
        
        return {
            "best_post_heatmap": heatmap,
            "engagement_trends": trends,
            "creator_leaderboard": leaderboard,
            "content_volume_scatter": []  # Can be enhanced later
        }
    except Exception as e:
        logger.error(f"Analysis data error: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch analysis data")

@app.get("/api/analysis/best-time")
@limiter.limit("20/minute")
async def get_best_posting_times(
    request: Request,
    current_user: User = Depends(get_any_authenticated_user),
    db: Session = Depends(get_db)
):
    """Get top 3 recommended posting slots"""
    try:
        analytics = get_analytics_engine(db)
        heatmap = analytics.get_best_post_times()
        
        # Find top 3 time slots
        best_times = []
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        for day_idx, day_data in enumerate(heatmap):
            for hour_idx, avg_views in enumerate(day_data):
                if avg_views > 0:
                    best_times.append({
                        "day": days[day_idx],
                        "hour": f"{hour_idx}:00" if hour_idx < 12 else f"{hour_idx-12}:00 PM" if hour_idx > 12 else "12:00 PM",
                        "avg_views": int(avg_views)
                    })
        
        # Sort by views and take top 3
        best_times.sort(key=lambda x: x["avg_views"], reverse=True)
        
        return {
            "recommended_times": best_times[:3] if best_times else [
                {"day": "Wednesday", "hour": "8:00 PM", "avg_views": 0},
                {"day": "Thursday", "hour": "7:00 PM", "avg_views": 0},
                {"day": "Tuesday", "hour": "9:00 PM", "avg_views": 0}
            ]
        }
    except Exception as e:
        logger.error(f"Best posting times error: {e}")
        return {
            "recommended_times": [
                {"day": "Wednesday", "hour": "8:00 PM", "avg_views": 0},
                {"day": "Thursday", "hour": "7:00 PM", "avg_views": 0},
                {"day": "Tuesday", "hour": "9:00 PM", "avg_views": 0}
            ]
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)