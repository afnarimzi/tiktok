#!/usr/bin/env python3
"""
Clear Mock Data Script
Removes all mock data from database, keeping only real scraped data
"""
import os
import sys
from datetime import datetime, timedelta
from database import SessionLocal
from models import Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob
from logger import logger

def clear_mock_data():
    """Remove all mock data, keep only real scraped data"""
    db = SessionLocal()
    
    try:
        print("🧹 Starting mock data cleanup...")
        print("=" * 50)
        
        # Get counts before cleanup
        total_profiles = db.query(Profile).count()
        total_transcripts = db.query(Transcript).count()
        total_hashtags = db.query(TrendingHashtag).count()
        total_songs = db.query(TrendingSong).count()
        
        print(f"📊 Current data counts:")
        print(f"   Profiles: {total_profiles}")
        print(f"   Transcripts: {total_transcripts}")
        print(f"   Hashtags: {total_hashtags}")
        print(f"   Songs: {total_songs}")
        print()
        
        # Real TikTok creators we scraped (keep these)
        real_creators = [
            "charlidamelio", "khaby.lame", "bellapoarch", "addisonre",
            "zachking", "tiktok", "willsmith", "kimberly.loaiza",
            "spencerx", "lorengray"
        ]
        
        # 1. Delete mock profiles (keep only real scraped ones)
        mock_profiles_deleted = db.query(Profile).filter(
            ~Profile.handle.in_(real_creators)
        ).delete(synchronize_session=False)
        
        # 2. Delete all transcripts (we only have mock transcripts currently)
        # Real transcripts would come from video scraping which we haven't done yet
        transcripts_deleted = db.query(Transcript).delete(synchronize_session=False)
        
        # 3. Delete all hashtags (all are mock data)
        hashtags_deleted = db.query(TrendingHashtag).delete(synchronize_session=False)
        
        # 4. Delete all songs (all are mock data)  
        songs_deleted = db.query(TrendingSong).delete(synchronize_session=False)
        
        # Commit all deletions
        db.commit()
        
        # Get counts after cleanup
        remaining_profiles = db.query(Profile).count()
        remaining_transcripts = db.query(Transcript).count()
        remaining_hashtags = db.query(TrendingHashtag).count()
        remaining_songs = db.query(TrendingSong).count()
        
        print("✅ Mock data cleanup completed!")
        print("=" * 50)
        print(f"🗑️  Deleted:")
        print(f"   Mock profiles: {mock_profiles_deleted}")
        print(f"   Mock transcripts: {transcripts_deleted}")
        print(f"   Mock hashtags: {hashtags_deleted}")
        print(f"   Mock songs: {songs_deleted}")
        print()
        print(f"📊 Remaining real data:")
        print(f"   Real profiles: {remaining_profiles}")
        print(f"   Real transcripts: {remaining_transcripts}")
        print(f"   Real hashtags: {remaining_hashtags}")
        print(f"   Real songs: {remaining_songs}")
        print()
        
        if remaining_profiles > 0:
            print("🎯 Real TikTok creators in database:")
            real_profiles = db.query(Profile).all()
            for profile in real_profiles:
                print(f"   @{profile.handle} - {profile.follower_count:,} followers")
        
        print()
        print("✅ Database now contains only REAL TikTok data!")
        print("🔄 Refresh your dashboard to see pure real data analytics")
        
    except Exception as e:
        print(f"❌ Error during cleanup: {e}")
        db.rollback()
    finally:
        db.close()

def confirm_cleanup():
    """Ask user confirmation before deleting data"""
    print("⚠️  MOCK DATA CLEANUP")
    print("=" * 50)
    print("This will DELETE all mock data and keep only real scraped TikTok data:")
    print()
    print("🗑️  Will DELETE:")
    print("   • All mock creator profiles (TechGuru2024, FoodieExplorer, etc.)")
    print("   • All mock video transcripts (127 videos)")
    print("   • All mock hashtags (#viral, #trending, etc.)")
    print("   • All mock songs")
    print()
    print("✅ Will KEEP:")
    print("   • Real TikTok creators (@charlidamelio, @khaby.lame, etc.)")
    print("   • Real follower counts and profile data")
    print()
    print("📊 Result: Pure real data analytics (no mixed data)")
    print()
    
    response = input("Do you want to proceed? (yes/no): ").lower().strip()
    
    if response in ['yes', 'y']:
        return True
    else:
        print("❌ Cleanup cancelled")
        return False

if __name__ == "__main__":
    if confirm_cleanup():
        clear_mock_data()
    else:
        print("No changes made to database")