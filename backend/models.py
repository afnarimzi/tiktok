"""
SQLAlchemy Database Models
All table definitions for TikTok Analytics Dashboard
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class User(Base):
    """User accounts with role-based access"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="viewer")  # admin, analyst, viewer
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)

class ScrapeJob(Base):
    """Track scraping operations and credit usage"""
    __tablename__ = "scrape_jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(String(100), nullable=False)  # comprehensive, basic, etc.
    status = Column(String(50), default="running")  # running, completed, failed
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    credits_used = Column(Integer, default=0)
    records_collected = Column(Integer, default=0)
    error_message = Column(Text, nullable=True)

class Profile(Base):
    """TikTok creator profiles"""
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    handle = Column(String(100), unique=True, index=True, nullable=False)
    display_name = Column(String(255), nullable=True)
    follower_count = Column(Integer, default=0)
    following_count = Column(Integer, default=0)
    likes_count = Column(Integer, default=0)
    video_count = Column(Integer, default=0)
    bio = Column(Text, nullable=True)
    avatar_local_path = Column(String(500), nullable=True)
    verified = Column(Boolean, default=False)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    scrape_job_id = Column(Integer, ForeignKey("scrape_jobs.id"), nullable=True)
    
    # Relationships
    scrape_job = relationship("ScrapeJob", back_populates="profiles")
    transcripts = relationship("Transcript", back_populates="profile")

class Transcript(Base):
    """Video transcripts with engagement data"""
    __tablename__ = "transcripts"
    
    id = Column(Integer, primary_key=True, index=True)
    video_id = Column(String(100), unique=True, index=True, nullable=False)
    video_url = Column(String(500), nullable=True)
    author_handle = Column(String(100), ForeignKey("profiles.handle"), nullable=True)
    description = Column(Text, nullable=True)
    transcript_text = Column(Text, nullable=True)
    word_count = Column(Integer, default=0)
    language = Column(String(10), default="en")
    
    # Engagement metrics
    likes = Column(Integer, default=0)
    views = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    duration_seconds = Column(Integer, nullable=True)
    posted_at = Column(DateTime(timezone=True), nullable=True)
    thumbnail_local_path = Column(String(500), nullable=True)
    has_transcript = Column(Boolean, default=True)
    engagement_rate = Column(Float, default=0.0)  # computed field
    content_category = Column(String(100), nullable=True)
    
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    scrape_job_id = Column(Integer, ForeignKey("scrape_jobs.id"), nullable=True)
    
    # Relationships
    profile = relationship("Profile", back_populates="transcripts")
    scrape_job = relationship("ScrapeJob", back_populates="transcripts")

class TrendingHashtag(Base):
    """Trending hashtags with usage statistics"""
    __tablename__ = "trending_hashtags"
    
    id = Column(Integer, primary_key=True, index=True)
    hashtag = Column(String(100), index=True, nullable=False)
    video_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    period = Column(Integer, default=7)  # days
    country = Column(String(10), default="US")
    is_newly_trending = Column(Boolean, default=False)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())

class TrendingSong(Base):
    """Trending songs and music"""
    __tablename__ = "trending_songs"
    
    id = Column(Integer, primary_key=True, index=True)
    song_id = Column(String(100), unique=True, index=True, nullable=True)
    title = Column(String(255), nullable=False)
    artist = Column(String(255), nullable=True)
    usage_count = Column(Integer, default=0)
    clip_url = Column(String(500), nullable=True)
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())

class AuditLog(Base):
    """System audit logs for security and monitoring"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)  # login, export, scrape, etc.
    resource = Column(String(255), nullable=True)  # what was accessed
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String(50), default="success")  # success, failed, error

# Add relationships back to ScrapeJob
ScrapeJob.profiles = relationship("Profile", back_populates="scrape_job")
ScrapeJob.transcripts = relationship("Transcript", back_populates="scrape_job")