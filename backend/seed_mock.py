#!/usr/bin/env python3
"""
Seed Mock Data for TikTok Analytics Dashboard
Creates realistic demo data for frontend development and testing
"""
import sys
import os
from datetime import datetime, timedelta
import random

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import SessionLocal
from models import Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob

def seed_profiles(db):
    """Add sample TikTok creator profiles"""
    print("📱 Adding sample profiles...")
    
    sample_profiles = [
        {
            "handle": "techguru2024",
            "display_name": "Tech Guru",
            "follower_count": 1250000,
            "following_count": 500,
            "likes_count": 15000000,
            "video_count": 342,
            "bio": "Tech reviews and tutorials 📱💻 | New video every Tuesday",
            "verified": True
        },
        {
            "handle": "dancequeen",
            "display_name": "Dance Queen",
            "follower_count": 890000,
            "following_count": 1200,
            "likes_count": 12000000,
            "video_count": 567,
            "bio": "Professional dancer 💃 | Teaching dance moves daily",
            "verified": True
        },
        {
            "handle": "foodiefinds",
            "display_name": "Foodie Finds",
            "follower_count": 650000,
            "following_count": 800,
            "likes_count": 8500000,
            "video_count": 234,
            "bio": "Food reviews & recipes 🍕🍰 | DM for collabs",
            "verified": False
        },
        {
            "handle": "comedyking",
            "display_name": "Comedy King",
            "follower_count": 2100000,
            "following_count": 300,
            "likes_count": 25000000,
            "video_count": 445,
            "bio": "Making you laugh daily 😂 | Stand-up comedian",
            "verified": True
        },
        {
            "handle": "fitnesslife",
            "display_name": "Fitness Life",
            "follower_count": 780000,
            "following_count": 600,
            "likes_count": 9200000,
            "video_count": 389,
            "bio": "Fitness coach & nutritionist 💪 | Transform your life",
            "verified": False
        },
        {
            "handle": "artcreator",
            "display_name": "Art Creator",
            "follower_count": 420000,
            "following_count": 900,
            "likes_count": 5800000,
            "video_count": 156,
            "bio": "Digital artist & designer 🎨 | Commission open",
            "verified": False
        },
        {
            "handle": "musicmaker",
            "display_name": "Music Maker",
            "follower_count": 1100000,
            "following_count": 400,
            "likes_count": 18000000,
            "video_count": 278,
            "bio": "Producer & songwriter 🎵 | Original beats daily",
            "verified": True
        },
        {
            "handle": "petlover",
            "display_name": "Pet Lover",
            "follower_count": 560000,
            "following_count": 1500,
            "likes_count": 7200000,
            "video_count": 445,
            "bio": "Cute pets & training tips 🐕🐱 | Rescue advocate",
            "verified": False
        }
    ]
    
    added_count = 0
    for profile_data in sample_profiles:
        existing = db.query(Profile).filter(Profile.handle == profile_data["handle"]).first()
        if not existing:
            profile = Profile(**profile_data)
            db.add(profile)
            added_count += 1
    
    db.commit()
    print(f"✅ Added {added_count} profiles")

def seed_transcripts(db):
    """Add sample video transcripts with engagement data"""
    print("🎬 Adding sample video transcripts...")
    
    sample_transcripts = [
        {
            "video_id": "vid_001",
            "author_handle": "techguru2024",
            "description": "iPhone 15 Pro Max Review - Is it worth the upgrade?",
            "transcript_text": "Hey everyone! Today I'm reviewing the new iPhone 15 Pro Max. The camera quality is absolutely incredible, especially in low light conditions. The new titanium build feels premium and the battery life is amazing. If you're coming from iPhone 12 or older, this is definitely worth the upgrade! The action button is a game changer and the USB-C finally arrived. Overall rating: 9/10.",
            "word_count": 58,
            "likes": 125000,
            "views": 2400000,
            "comments": 8500,
            "shares": 12000,
            "posted_at": datetime.utcnow() - timedelta(days=2),
            "engagement_rate": 6.1,
            "content_category": "tech"
        },
        {
            "video_id": "vid_002", 
            "author_handle": "dancequeen",
            "description": "Learn this viral dance in 60 seconds! 💃",
            "transcript_text": "Okay dancers, let's break down this viral dance step by step! First, step to the right, then pop your hip, now add the arm movement like this. Remember to keep the beat and have fun with it! Practice makes perfect, so don't worry if you don't get it right away. Tag me when you try it!",
            "word_count": 48,
            "likes": 89000,
            "views": 1800000,
            "comments": 5200,
            "shares": 15000,
            "posted_at": datetime.utcnow() - timedelta(days=1),
            "engagement_rate": 6.0,
            "content_category": "dance"
        },
        {
            "video_id": "vid_003",
            "author_handle": "foodiefinds", 
            "description": "5-minute chocolate mug cake recipe! 🍰",
            "transcript_text": "Craving chocolate cake but don't want to bake a whole cake? This 5-minute mug cake is perfect! Mix 4 tablespoons flour, 4 tablespoons cocoa powder, 4 tablespoons sugar, and 3 tablespoons milk in a mug. Microwave for 90 seconds and you have a warm, gooey chocolate cake. Top with ice cream for the ultimate treat! So easy and delicious.",
            "word_count": 52,
            "likes": 67000,
            "views": 1200000,
            "comments": 3400,
            "shares": 8900,
            "posted_at": datetime.utcnow() - timedelta(days=3),
            "engagement_rate": 6.6,
            "content_category": "food"
        },
        {
            "video_id": "vid_004",
            "author_handle": "comedyking",
            "description": "When you realize it's Monday again 😭",
            "transcript_text": "Me on Sunday night: I'm going to be so productive this week! Me on Monday morning: Why does Monday exist? Who invented Monday? I want to speak to Monday's manager! Can we just skip to Friday? Anyone else feel personally attacked by calendars? Monday should be optional, change my mind!",
            "word_count": 45,
            "likes": 156000,
            "views": 3200000,
            "comments": 12000,
            "shares": 18000,
            "posted_at": datetime.utcnow() - timedelta(hours=12),
            "engagement_rate": 5.8,
            "content_category": "comedy"
        },
        {
            "video_id": "vid_005",
            "author_handle": "fitnesslife",
            "description": "10-minute morning workout routine ⚡",
            "transcript_text": "Good morning fitness family! Let's start the day with this energizing 10-minute workout. We'll do jumping jacks, push-ups, squats, and planks. Remember, consistency is key! Even 10 minutes a day can make a huge difference in your fitness journey. Let's go! No equipment needed, just your body weight.",
            "word_count": 46,
            "likes": 78000,
            "views": 1500000,
            "comments": 4200,
            "shares": 9500,
            "posted_at": datetime.utcnow() - timedelta(days=1, hours=6),
            "engagement_rate": 6.1,
            "content_category": "fitness"
        },
        {
            "video_id": "vid_006",
            "author_handle": "artcreator",
            "description": "Digital art time-lapse: Fantasy landscape 🎨",
            "transcript_text": "Creating a magical fantasy landscape today! Starting with the basic composition, adding mountains in the background, then the mystical forest. The lighting is crucial for that magical feel. Adding some floating islands and a dragon in the distance. This piece took about 6 hours total. Hope you enjoyed the process!",
            "word_count": 44,
            "likes": 45000,
            "views": 890000,
            "comments": 2100,
            "shares": 3400,
            "posted_at": datetime.utcnow() - timedelta(days=4),
            "engagement_rate": 5.7,
            "content_category": "art"
        },
        {
            "video_id": "vid_007",
            "author_handle": "musicmaker",
            "description": "Making a beat from scratch in 2 minutes! 🎵",
            "transcript_text": "Let's create a fire beat from nothing! Starting with a simple drum pattern, adding some 808s for that bass. Now layering in a melody with this synth. Adding some hi-hats for groove and a snare roll for transition. The key is keeping it simple but catchy. This beat is free to use, link in bio!",
            "word_count": 49,
            "likes": 92000,
            "views": 1900000,
            "comments": 6800,
            "shares": 11000,
            "posted_at": datetime.utcnow() - timedelta(days=2, hours=8),
            "engagement_rate": 5.8,
            "content_category": "music"
        },
        {
            "video_id": "vid_008",
            "author_handle": "petlover",
            "description": "Teaching my dog a new trick! 🐕",
            "transcript_text": "Today we're teaching Max how to play dead! Start with your dog in the down position, then use a treat to guide their head to the side. Say 'bang' and gently help them roll over. Reward immediately! It might take a few tries but be patient. Max is such a good boy! Remember, positive reinforcement works best.",
            "word_count": 51,
            "likes": 73000,
            "views": 1300000,
            "comments": 4900,
            "shares": 7200,
            "posted_at": datetime.utcnow() - timedelta(days=3, hours=4),
            "engagement_rate": 6.5,
            "content_category": "pets"
        }
    ]
    
    added_count = 0
    for transcript_data in sample_transcripts:
        existing = db.query(Transcript).filter(Transcript.video_id == transcript_data["video_id"]).first()
        if not existing:
            transcript = Transcript(**transcript_data)
            db.add(transcript)
            added_count += 1
    
    db.commit()
    print(f"✅ Added {added_count} video transcripts")

def seed_hashtags(db):
    """Add trending hashtags data"""
    print("🏷️ Adding trending hashtags...")
    
    sample_hashtags = [
        {"hashtag": "fyp", "video_count": 1250000, "view_count": 850000000, "is_newly_trending": False},
        {"hashtag": "viral", "video_count": 890000, "view_count": 650000000, "is_newly_trending": True},
        {"hashtag": "trending", "video_count": 750000, "view_count": 520000000, "is_newly_trending": False},
        {"hashtag": "dance", "video_count": 680000, "view_count": 480000000, "is_newly_trending": False},
        {"hashtag": "comedy", "video_count": 590000, "view_count": 420000000, "is_newly_trending": True},
        {"hashtag": "food", "video_count": 520000, "view_count": 380000000, "is_newly_trending": False},
        {"hashtag": "tech", "video_count": 450000, "view_count": 320000000, "is_newly_trending": True},
        {"hashtag": "fitness", "video_count": 380000, "view_count": 280000000, "is_newly_trending": False},
        {"hashtag": "tutorial", "video_count": 320000, "view_count": 240000000, "is_newly_trending": False},
        {"hashtag": "lifestyle", "video_count": 290000, "view_count": 210000000, "is_newly_trending": True},
        {"hashtag": "art", "video_count": 250000, "view_count": 180000000, "is_newly_trending": False},
        {"hashtag": "music", "video_count": 420000, "view_count": 310000000, "is_newly_trending": True},
        {"hashtag": "pets", "video_count": 340000, "view_count": 250000000, "is_newly_trending": False},
        {"hashtag": "diy", "video_count": 280000, "view_count": 200000000, "is_newly_trending": True},
        {"hashtag": "motivation", "video_count": 220000, "view_count": 160000000, "is_newly_trending": False}
    ]
    
    added_count = 0
    for hashtag_data in sample_hashtags:
        existing = db.query(TrendingHashtag).filter(TrendingHashtag.hashtag == hashtag_data["hashtag"]).first()
        if not existing:
            hashtag = TrendingHashtag(
                hashtag=hashtag_data["hashtag"],
                video_count=hashtag_data["video_count"],
                view_count=hashtag_data["view_count"],
                period=7,
                country="US",
                is_newly_trending=hashtag_data["is_newly_trending"]
            )
            db.add(hashtag)
            added_count += 1
    
    db.commit()
    print(f"✅ Added {added_count} trending hashtags")

def seed_songs(db):
    """Add trending songs data"""
    print("🎵 Adding trending songs...")
    
    sample_songs = [
        {"title": "Flowers", "artist": "Miley Cyrus", "usage_count": 450000},
        {"title": "Anti-Hero", "artist": "Taylor Swift", "usage_count": 380000},
        {"title": "As It Was", "artist": "Harry Styles", "usage_count": 320000},
        {"title": "Heat Waves", "artist": "Glass Animals", "usage_count": 290000},
        {"title": "Bad Habit", "artist": "Steve Lacy", "usage_count": 250000},
        {"title": "Unholy", "artist": "Sam Smith ft. Kim Petras", "usage_count": 220000},
        {"title": "Shivers", "artist": "Ed Sheeran", "usage_count": 200000},
        {"title": "Stay", "artist": "The Kid LAROI & Justin Bieber", "usage_count": 180000},
        {"title": "Good 4 U", "artist": "Olivia Rodrigo", "usage_count": 160000},
        {"title": "Levitating", "artist": "Dua Lipa", "usage_count": 140000}
    ]
    
    added_count = 0
    for song_data in sample_songs:
        existing = db.query(TrendingSong).filter(
            TrendingSong.title == song_data["title"],
            TrendingSong.artist == song_data["artist"]
        ).first()
        if not existing:
            song = TrendingSong(**song_data)
            db.add(song)
            added_count += 1
    
    db.commit()
    print(f"✅ Added {added_count} trending songs")

def seed_scrape_jobs(db):
    """Add sample scrape job history"""
    print("📊 Adding scrape job history...")
    
    # Add a completed scrape job
    existing_job = db.query(ScrapeJob).first()
    if not existing_job:
        scrape_job = ScrapeJob(
            job_type="comprehensive_scrape",
            status="completed",
            started_at=datetime.utcnow() - timedelta(days=1),
            completed_at=datetime.utcnow() - timedelta(days=1) + timedelta(minutes=45),
            credits_used=68,
            records_collected=8  # profiles + transcripts + hashtags + songs
        )
        db.add(scrape_job)
        db.commit()
        print("✅ Added scrape job history")
    else:
        print("✅ Scrape job history already exists")

def main():
    """Main function to seed all mock data"""
    print("🌱 Seeding TikTok Analytics Dashboard with Mock Data")
    print("=" * 60)
    
    db = SessionLocal()
    try:
        # Seed all data types
        seed_profiles(db)
        seed_transcripts(db)
        seed_hashtags(db)
        seed_songs(db)
        seed_scrape_jobs(db)
        
        print("\n" + "=" * 60)
        print("🎉 Mock data seeding completed successfully!")
        print("📊 Your dashboard now has realistic demo data for testing")
        print("🔄 Restart your server to see all the changes")
        print("\n📈 Data Summary:")
        
        # Show summary
        profile_count = db.query(Profile).count()
        transcript_count = db.query(Transcript).count()
        hashtag_count = db.query(TrendingHashtag).count()
        song_count = db.query(TrendingSong).count()
        
        print(f"   • {profile_count} Creator Profiles")
        print(f"   • {transcript_count} Video Transcripts")
        print(f"   • {hashtag_count} Trending Hashtags")
        print(f"   • {song_count} Trending Songs")
        
        print("\n🚀 Ready for frontend development!")
        
    except Exception as e:
        print(f"❌ Error seeding mock data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()