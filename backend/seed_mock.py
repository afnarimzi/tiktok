"""
Mock Data Seeder for TikTok Analytics Dashboard
Creates realistic fake data for offline development
"""
import random
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal, create_tables
from models import User, Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob
from auth import AuthManager

def create_mock_data():
    """Generate comprehensive mock data"""
    print("🌱 Seeding mock data for TikTok Analytics Dashboard")
    print("=" * 60)
    
    # Create database tables
    create_tables()
    db = SessionLocal()
    
    try:
        # Clear existing data
        db.query(Transcript).delete()
        db.query(Profile).delete()
        db.query(TrendingHashtag).delete()
        db.query(TrendingSong).delete()
        db.query(ScrapeJob).delete()
        db.commit()
        
        # 1. Create demo users
        print("👥 Creating demo users...")
        demo_users = [
            {"email": "admin@demo.com", "password": "Demo@1234", "role": "admin"},
            {"email": "analyst@demo.com", "password": "Demo@1234", "role": "analyst"},
            {"email": "viewer@demo.com", "password": "Demo@1234", "role": "viewer"}
        ]
        
        for user_data in demo_users:
            existing_user = db.query(User).filter(User.email == user_data["email"]).first()
            if not existing_user:
                hashed_password = AuthManager.get_password_hash(user_data["password"])
                user = User(
                    email=user_data["email"],
                    hashed_password=hashed_password,
                    role=user_data["role"],
                    is_active=True
                )
                db.add(user)
        db.commit()
        
        # 2. Create scrape job record
        print("📊 Creating scrape job record...")
        scrape_job = ScrapeJob(
            job_type="mock_data_seed",
            status="completed",
            started_at=datetime.utcnow() - timedelta(hours=1),
            completed_at=datetime.utcnow(),
            credits_used=0,
            records_collected=0
        )
        db.add(scrape_job)
        db.commit()
        
        # 3. Create realistic creator profiles
        print("👥 Creating creator profiles...")
        creator_handles = [
            "charlidamelio", "addisonre", "zachking", "lorengray", "riyaz.14",
            "avani", "dixiedamelio", "spencerx", "michaelle", "gilmhercruz",
            "jamescharles", "brentrivera", "babyariel", "jacobsartorius", "camerondallas"
        ]
        
        display_names = [
            "Charli D'Amelio", "Addison Rae", "Zach King", "Loren Gray", "Riyaz Aly",
            "Avani Gregg", "Dixie D'Amelio", "Spencer X", "Michael Le", "Gil Croes",
            "James Charles", "Brent Rivera", "Baby Ariel", "Jacob Sartorius", "Cameron Dallas"
        ]
        
        bios = [
            "✨ 19 | CT ✨ Dunkin partner ☕️",
            "Louisiana 💛 CEO of Item Beauty",
            "I make magic videos 🎩✨",
            "Singer 🎤 Dreamer ✨",
            "Actor | Model | Influencer 🎬",
            "Makeup artist 💄 Beauty creator",
            "Singer 🎵 Charli's sister 💕",
            "Beatboxer 🎵 Music producer",
            "Dancer 💃 Choreographer",
            "Content creator from Aruba 🏝️",
            "Hi sisters! 💄 Beauty guru",
            "Actor & Content Creator 🎬",
            "Singer & Actress 🎭🎤",
            "Singer & Social Media Star 🌟",
            "Actor & Content Creator 📱"
        ]
        
        profiles_created = 0
        for i, handle in enumerate(creator_handles):
            # Generate realistic follower counts (5k to 5M range)
            follower_count = random.randint(50000, 5000000)
            following_count = random.randint(100, 2000)
            likes_count = follower_count * random.randint(10, 50)
            video_count = random.randint(50, 500)
            
            profile = Profile(
                handle=handle,
                display_name=display_names[i],
                follower_count=follower_count,
                following_count=following_count,
                likes_count=likes_count,
                video_count=video_count,
                bio=bios[i],
                avatar_local_path=f"/static/images/avatar_{handle}.jpg",  # Mock local path
                verified=random.choice([True, False]),
                scrape_job_id=scrape_job.id
            )
            db.add(profile)
            profiles_created += 1
        
        db.commit()
        
        # 4. Create realistic video transcripts with weighted posting times
        print("📝 Creating video transcripts...")
        
        # TikTok-style hooks and content
        hooks = [
            "Wait for it...", "You need to see this", "POV:", "No way this worked",
            "The trick is", "This is why", "Here's how", "Watch this", "Try this",
            "Don't scroll", "This changed everything", "You won't believe",
            "The secret to", "Everyone needs to know", "This is insane"
        ]
        
        ctas = [
            "Follow for more!", "Like if you agree", "Comment below",
            "Share this with friends", "Tag someone who needs this",
            "Save this for later", "Which one are you?", "Let me know your thoughts"
        ]
        
        topics = [
            "fitness", "food", "tech", "fashion", "travel", "comedy", "dance",
            "beauty", "lifestyle", "education", "pets", "music", "art", "diy"
        ]
        
        # Generate 120 videos spread across 7 days with realistic patterns
        transcripts_created = 0
        base_date = datetime.utcnow() - timedelta(days=7)
        
        for day in range(7):
            # More videos on Tue/Wed/Thu (peak days)
            if day in [1, 2, 3]:  # Tuesday, Wednesday, Thursday
                videos_per_day = random.randint(20, 25)
            else:
                videos_per_day = random.randint(12, 18)
            
            for _ in range(videos_per_day):
                # Weight posting times toward 7-9 PM for heatmap pattern
                hour_weights = [1] * 24
                hour_weights[19] = 8  # 7 PM
                hour_weights[20] = 10  # 8 PM  
                hour_weights[21] = 8  # 9 PM
                hour_weights[18] = 5  # 6 PM
                hour_weights[22] = 5  # 10 PM
                
                hour = random.choices(range(24), weights=hour_weights)[0]
                minute = random.randint(0, 59)
                
                posted_at = base_date + timedelta(days=day, hours=hour, minutes=minute)
                
                # Generate realistic engagement metrics
                views = random.randint(5000, 15000000)  # 5k to 15M views
                likes = int(views * random.uniform(0.02, 0.08))  # 2-8% like rate
                comments = int(views * random.uniform(0.001, 0.005))  # 0.1-0.5% comment rate
                shares = int(views * random.uniform(0.0005, 0.002))  # 0.05-0.2% share rate
                
                engagement_rate = ((likes + comments + shares) / views) * 100
                
                # Generate realistic transcript
                hook = random.choice(hooks)
                topic = random.choice(topics)
                cta = random.choice(ctas)
                
                transcript_text = f"{hook} So I tried this {topic} hack and it actually worked! " \
                                f"The key is to be consistent and patient. I've been doing this for weeks now " \
                                f"and the results are amazing. {cta}"
                
                description = f"Trying the viral {topic} trend! #fyp #viral #{topic}"
                
                transcript = Transcript(
                    video_id=f"video_{transcripts_created + 1}_{random.randint(1000, 9999)}",
                    video_url=f"https://tiktok.com/@{random.choice(creator_handles)}/video/{random.randint(7000000000000000000, 7999999999999999999)}",
                    author_handle=random.choice(creator_handles),
                    description=description,
                    transcript_text=transcript_text,
                    word_count=len(transcript_text.split()),
                    language="en",
                    likes=likes,
                    views=views,
                    comments=comments,
                    shares=shares,
                    duration_seconds=random.randint(15, 180),
                    posted_at=posted_at,
                    thumbnail_local_path=f"/static/images/thumb_{transcripts_created + 1}.jpg",
                    has_transcript=True,
                    engagement_rate=round(engagement_rate, 2),
                    content_category=topic,
                    scrape_job_id=scrape_job.id
                )
                
                db.add(transcript)
                transcripts_created += 1
        
        db.commit()
        
        # 5. Create trending hashtags
        print("🏷️ Creating trending hashtags...")
        hashtag_names = [
            "fyp", "viral", "trending", "foryoupage", "CapCut", "LearnOnTikTok",
            "comedy", "dance", "fitness", "food", "fashion", "travel", "beauty",
            "lifestyle", "music", "art", "diy", "pets", "tech", "education",
            "motivation", "funny", "relatable", "aesthetic", "selfcare",
            "workout", "recipe", "ootd", "makeup", "skincare", "haircare",
            "productivity", "study", "college", "work", "entrepreneur",
            "mindset", "positivity", "inspiration", "creative", "artist"
        ]
        
        hashtags_created = 0
        for hashtag_name in hashtag_names:
            video_count = random.randint(1000, 50000)
            view_count = video_count * random.randint(1000, 10000)
            
            hashtag = TrendingHashtag(
                hashtag=hashtag_name,
                video_count=video_count,
                view_count=view_count,
                period=7,
                country="US",
                is_newly_trending=random.choice([True, False])
            )
            db.add(hashtag)
            hashtags_created += 1
        
        db.commit()
        
        # 6. Create trending songs
        print("🎵 Creating trending songs...")
        songs_data = [
            ("Flowers", "Miley Cyrus", 45000),
            ("Anti-Hero", "Taylor Swift", 38000),
            ("Unholy", "Sam Smith ft. Kim Petras", 42000),
            ("As It Was", "Harry Styles", 35000),
            ("Heat Waves", "Glass Animals", 28000),
            ("Bad Habit", "Steve Lacy", 33000),
            ("About Damn Time", "Lizzo", 31000),
            ("Running Up That Hill", "Kate Bush", 29000),
            ("I'm Good (Blue)", "David Guetta & Bebe Rexha", 26000),
            ("Tití Me Preguntó", "Bad Bunny", 24000),
            ("Left and Right", "Charlie Puth ft. Jung Kook", 22000),
            ("First Class", "Jack Harlow", 25000)
        ]
        
        songs_created = 0
        for title, artist, usage_count in songs_data:
            song = TrendingSong(
                song_id=f"song_{songs_created + 1}_{random.randint(1000, 9999)}",
                title=title,
                artist=artist,
                usage_count=usage_count,
                clip_url=f"https://sf16-ies-music-va.tiktokcdn.com/obj/musically-maliva-obj/{random.randint(1000000, 9999999)}.mp3"
            )
            db.add(song)
            songs_created += 1
        
        db.commit()
        
        # 7. Update scrape job with final counts
        scrape_job.records_collected = profiles_created + transcripts_created + hashtags_created + songs_created
        scrape_job.status = "completed"
        scrape_job.completed_at = datetime.utcnow()
        db.commit()
        
        print("=" * 60)
        print("✅ MOCK DATA SEEDING COMPLETE!")
        print("=" * 60)
        print(f"📊 SUMMARY:")
        print(f"   • {profiles_created} creator profiles")
        print(f"   • {transcripts_created} video transcripts")
        print(f"   • {hashtags_created} trending hashtags") 
        print(f"   • {songs_created} trending songs")
        print(f"   • Total records: {scrape_job.records_collected}")
        print("=" * 60)
        print("🔑 LOGIN CREDENTIALS:")
        print("   • admin@demo.com / Demo@1234 (admin)")
        print("   • analyst@demo.com / Demo@1234 (analyst)")
        print("   • viewer@demo.com / Demo@1234 (viewer)")
        print("=" * 60)
        print("🚀 Ready to start backend server:")
        print("   uvicorn main:app --reload")
        print("=" * 60)
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_mock_data()