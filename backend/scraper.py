"""
TikTok Data Scraper using Scrape Creators API
Comprehensive scraping with credit budget management
"""
import os
import time
import asyncio
import httpx
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from database import SessionLocal
from models import Profile, Transcript, TrendingHashtag, TrendingSong, ScrapeJob
from image_cache import ImageCache
from logger import logger, log_scrape_event

load_dotenv()

class TikTokScraper:
    """Main scraper class for TikTok data collection"""
    
    def __init__(self):
        self.api_key = os.getenv("SCRAPE_CREATORS_API_KEY")
        self.base_url = "https://api.scrapecreators.com"
        self.headers = {"x-api-key": self.api_key}
        self.credits_remaining = 100  # Will be updated from API responses
        self.session = None
        self.db = None
        self.scrape_job = None
        
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = httpx.AsyncClient(timeout=30.0)
        self.db = SessionLocal()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.aclose()
        if self.db:
            self.db.close()
    
    def create_scrape_job(self) -> ScrapeJob:
        """Create new scrape job record"""
        job = ScrapeJob(
            job_type="comprehensive_scrape",
            status="running",
            started_at=datetime.utcnow(),
            credits_used=0,
            records_collected=0
        )
        self.db.add(job)
        self.db.commit()
        self.scrape_job = job
        logger.info(f"Created scrape job {job.id}")
        return job
    
    def update_scrape_job(self, status: str = None, error: str = None):
        """Update scrape job status"""
        if self.scrape_job:
            if status:
                self.scrape_job.status = status
            if status == "completed":
                self.scrape_job.completed_at = datetime.utcnow()
            if error:
                self.scrape_job.error_message = error
            self.db.commit()
    
    async def make_api_call(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make API call with error handling and credit tracking"""
        if self.credits_remaining < 15:
            logger.warning("Insufficient credits remaining, stopping scrape")
            return None
        
        try:
            url = f"{self.base_url}{endpoint}"
            logger.info(f"API Call: {endpoint} with params {params}")
            
            response = await self.session.get(url, headers=self.headers, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Update credits from response
            if 'credits_remaining' in data:
                self.credits_remaining = data['credits_remaining']
                logger.info(f"Credits remaining: {self.credits_remaining}")
            
            # Update scrape job credits
            if self.scrape_job:
                self.scrape_job.credits_used += 1
                self.db.commit()
            
            # Rate limiting
            await asyncio.sleep(1)
            
            log_scrape_event(endpoint, credits_used=1, records_saved=0, status="success")
            return data
            
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error for {endpoint}: {e.response.status_code}")
            log_scrape_event(endpoint, credits_used=1, records_saved=0, status="http_error")
            return None
        except Exception as e:
            logger.error(f"Error calling {endpoint}: {e}")
            log_scrape_event(endpoint, credits_used=1, records_saved=0, status="error")
            return None
    
    async def scrape_popular_videos(self) -> List[Dict]:
        """Scrape popular videos from past 7 days"""
        logger.info("🎬 Scraping popular videos...")
        all_videos = []
        
        # Call 3 times with cursor for more data
        cursor = None
        for page in range(3):
            params = {"period": 7, "country": "US"}
            if cursor:
                params["cursor"] = cursor
            
            data = await self.make_api_call("/v2/tiktok/ads/popular/videos", params)
            if not data or 'data' not in data:
                break
            
            videos = data['data']
            all_videos.extend(videos)
            
            # Get cursor for next page
            cursor = data.get('next_cursor')
            if not cursor:
                break
        
        logger.info(f"Found {len(all_videos)} popular videos")
        return all_videos
    
    async def scrape_popular_hashtags(self) -> List[Dict]:
        """Scrape popular hashtags from past 7 days"""
        logger.info("🏷️ Scraping popular hashtags...")
        all_hashtags = []
        
        # Call 2 times with cursor
        cursor = None
        for page in range(2):
            params = {"period": 7, "country": "US"}
            if cursor:
                params["cursor"] = cursor
            
            data = await self.make_api_call("/v2/tiktok/ads/popular/hashtags", params)
            if not data or 'data' not in data:
                break
            
            hashtags = data['data']
            all_hashtags.extend(hashtags)
            
            cursor = data.get('next_cursor')
            if not cursor:
                break
        
        logger.info(f"Found {len(all_hashtags)} popular hashtags")
        return all_hashtags
    
    async def scrape_popular_creators(self) -> List[Dict]:
        """Scrape popular creators"""
        logger.info("👥 Scraping popular creators...")
        all_creators = []
        
        # Call 2 times with cursor
        cursor = None
        for page in range(2):
            params = {"country": "US"}
            if cursor:
                params["cursor"] = cursor
            
            data = await self.make_api_call("/v2/tiktok/ads/popular/creators", params)
            if not data or 'data' not in data:
                break
            
            creators = data['data']
            all_creators.extend(creators)
            
            cursor = data.get('next_cursor')
            if not cursor:
                break
        
        logger.info(f"Found {len(all_creators)} popular creators")
        return all_creators
    
    async def scrape_profile_details(self, handles: List[str]) -> List[Dict]:
        """Scrape detailed profile information for top creators"""
        logger.info(f"📋 Scraping profile details for {len(handles)} creators...")
        profiles = []
        
        for handle in handles[:10]:  # Limit to top 10 to manage credits
            if self.credits_remaining < 15:
                break
            
            data = await self.make_api_call("/v1/tiktok/profile", {"handle": handle})
            if data and 'data' in data:
                profiles.append(data['data'])
        
        logger.info(f"Scraped {len(profiles)} profile details")
        return profiles
    
    async def scrape_user_posts(self, handles: List[str]) -> List[Dict]:
        """Scrape recent posts for top creators"""
        logger.info(f"📱 Scraping user posts for {len(handles)} creators...")
        all_posts = []
        
        for handle in handles[:10]:  # Same 10 creators
            if self.credits_remaining < 15:
                break
            
            data = await self.make_api_call("/v1/tiktok/user/posts", {"handle": handle})
            if data and 'data' in data:
                posts = data['data']
                all_posts.extend(posts)
        
        logger.info(f"Scraped {len(all_posts)} user posts")
        return all_posts
    
    async def scrape_video_transcripts(self, video_urls: List[str]) -> List[Dict]:
        """Scrape transcripts for top videos"""
        logger.info(f"📝 Scraping transcripts for {len(video_urls)} videos...")
        transcripts = []
        
        for url in video_urls[:40]:  # Limit to top 40 most-viewed
            if self.credits_remaining < 15:
                break
            
            data = await self.make_api_call("/v1/tiktok/video/transcript", {"url": url})
            if data and 'data' in data:
                transcript_data = data['data']
                transcript_data['video_url'] = url  # Add URL for reference
                transcripts.append(transcript_data)
        
        logger.info(f"Scraped {len(transcripts)} transcripts")
        return transcripts
    
    async def scrape_popular_music(self) -> List[Dict]:
        """Scrape popular music from past 7 days"""
        logger.info("🎵 Scraping popular music...")
        
        data = await self.make_api_call("/v2/tiktok/ads/popular/music", {"period": 7})
        if data and 'data' in data:
            music = data['data']
            logger.info(f"Found {len(music)} popular songs")
            return music
        
        return []
    
    def save_profiles(self, profiles_data: List[Dict]):
        """Save profile data to database"""
        logger.info(f"💾 Saving {len(profiles_data)} profiles...")
        saved_count = 0
        
        for profile_data in profiles_data:
            try:
                # Check if profile already exists
                handle = profile_data.get('handle', '').replace('@', '')
                if not handle:
                    continue
                
                existing = self.db.query(Profile).filter(Profile.handle == handle).first()
                if existing:
                    continue
                
                # Download avatar image
                avatar_url = profile_data.get('avatar_url')
                avatar_local_path = None
                if avatar_url:
                    avatar_local_path = ImageCache.download_image_sync(avatar_url)
                
                profile = Profile(
                    handle=handle,
                    display_name=profile_data.get('display_name', ''),
                    follower_count=profile_data.get('follower_count', 0),
                    following_count=profile_data.get('following_count', 0),
                    likes_count=profile_data.get('likes_count', 0),
                    video_count=profile_data.get('video_count', 0),
                    bio=profile_data.get('bio', ''),
                    avatar_local_path=avatar_local_path,
                    verified=profile_data.get('verified', False),
                    scrape_job_id=self.scrape_job.id if self.scrape_job else None
                )
                
                self.db.add(profile)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Error saving profile {profile_data.get('handle', 'unknown')}: {e}")
        
        self.db.commit()
        logger.info(f"✅ Saved {saved_count} profiles")
        return saved_count
    
    def save_transcripts(self, transcripts_data: List[Dict], videos_data: List[Dict] = None):
        """Save transcript and video data to database"""
        logger.info(f"💾 Saving {len(transcripts_data)} transcripts...")
        saved_count = 0
        
        # Create video lookup for additional metadata
        video_lookup = {}
        if videos_data:
            for video in videos_data:
                video_id = video.get('video_id') or video.get('id')
                if video_id:
                    video_lookup[video_id] = video
        
        for transcript_data in transcripts_data:
            try:
                video_id = transcript_data.get('video_id') or transcript_data.get('id')
                if not video_id:
                    continue
                
                # Check if transcript already exists
                existing = self.db.query(Transcript).filter(Transcript.video_id == video_id).first()
                if existing:
                    continue
                
                # Get additional video metadata
                video_meta = video_lookup.get(video_id, {})
                
                # Download thumbnail
                thumbnail_url = transcript_data.get('thumbnail_url') or video_meta.get('thumbnail_url')
                thumbnail_local_path = None
                if thumbnail_url:
                    thumbnail_local_path = ImageCache.download_image_sync(thumbnail_url)
                
                # Calculate engagement rate
                likes = transcript_data.get('likes', 0) or video_meta.get('likes', 0)
                views = transcript_data.get('views', 0) or video_meta.get('views', 0)
                comments = transcript_data.get('comments', 0) or video_meta.get('comments', 0)
                shares = transcript_data.get('shares', 0) or video_meta.get('shares', 0)
                
                engagement_rate = 0.0
                if views > 0:
                    engagement_rate = ((likes + comments + shares) / views) * 100
                
                # Parse posted date
                posted_at = None
                posted_str = transcript_data.get('posted_at') or video_meta.get('posted_at')
                if posted_str:
                    try:
                        posted_at = datetime.fromisoformat(posted_str.replace('Z', '+00:00'))
                    except:
                        pass
                
                transcript = Transcript(
                    video_id=video_id,
                    video_url=transcript_data.get('video_url'),
                    author_handle=transcript_data.get('author_handle', '').replace('@', ''),
                    description=transcript_data.get('description', ''),
                    transcript_text=transcript_data.get('transcript', ''),
                    word_count=len(transcript_data.get('transcript', '').split()) if transcript_data.get('transcript') else 0,
                    language=transcript_data.get('language', 'en'),
                    likes=likes,
                    views=views,
                    comments=comments,
                    shares=shares,
                    duration_seconds=transcript_data.get('duration', 0),
                    posted_at=posted_at,
                    thumbnail_local_path=thumbnail_local_path,
                    has_transcript=bool(transcript_data.get('transcript')),
                    engagement_rate=engagement_rate,
                    content_category=transcript_data.get('category'),
                    scrape_job_id=self.scrape_job.id if self.scrape_job else None
                )
                
                self.db.add(transcript)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Error saving transcript {transcript_data.get('video_id', 'unknown')}: {e}")
        
        self.db.commit()
        logger.info(f"✅ Saved {saved_count} transcripts")
        return saved_count
    
    def save_hashtags(self, hashtags_data: List[Dict]):
        """Save hashtag data to database"""
        logger.info(f"💾 Saving {len(hashtags_data)} hashtags...")
        saved_count = 0
        
        for hashtag_data in hashtags_data:
            try:
                hashtag_name = hashtag_data.get('hashtag', '').replace('#', '')
                if not hashtag_name:
                    continue
                
                # Check if hashtag already exists for this period
                existing = self.db.query(TrendingHashtag).filter(
                    TrendingHashtag.hashtag == hashtag_name,
                    TrendingHashtag.scraped_at >= datetime.utcnow() - timedelta(days=1)
                ).first()
                
                if existing:
                    continue
                
                hashtag = TrendingHashtag(
                    hashtag=hashtag_name,
                    video_count=hashtag_data.get('video_count', 0),
                    view_count=hashtag_data.get('view_count', 0),
                    period=7,
                    country="US",
                    is_newly_trending=hashtag_data.get('is_trending', False)
                )
                
                self.db.add(hashtag)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Error saving hashtag {hashtag_data.get('hashtag', 'unknown')}: {e}")
        
        self.db.commit()
        logger.info(f"✅ Saved {saved_count} hashtags")
        return saved_count
    
    def save_songs(self, songs_data: List[Dict]):
        """Save song data to database"""
        logger.info(f"💾 Saving {len(songs_data)} songs...")
        saved_count = 0
        
        for song_data in songs_data:
            try:
                song_id = song_data.get('song_id') or song_data.get('id')
                title = song_data.get('title', '')
                
                if not title:
                    continue
                
                # Check if song already exists
                existing = self.db.query(TrendingSong).filter(
                    TrendingSong.title == title,
                    TrendingSong.artist == song_data.get('artist', '')
                ).first()
                
                if existing:
                    existing.usage_count = song_data.get('usage_count', 0)
                    self.db.commit()
                    continue
                
                song = TrendingSong(
                    song_id=song_id,
                    title=title,
                    artist=song_data.get('artist', ''),
                    usage_count=song_data.get('usage_count', 0),
                    clip_url=song_data.get('clip_url')
                )
                
                self.db.add(song)
                saved_count += 1
                
            except Exception as e:
                logger.error(f"Error saving song {song_data.get('title', 'unknown')}: {e}")
        
        self.db.commit()
        logger.info(f"✅ Saved {saved_count} songs")
        return saved_count
    
    async def run_comprehensive_scrape(self):
        """Run the complete scraping workflow"""
        logger.info("🚀 Starting comprehensive TikTok scrape")
        logger.info("=" * 60)
        
        try:
            # Create scrape job
            self.create_scrape_job()
            
            total_records = 0
            
            # 1. Scrape popular videos (3 credits)
            videos_data = await self.scrape_popular_videos()
            if videos_data:
                # Extract video URLs for transcript scraping (sort by views)
                video_urls = []
                for video in sorted(videos_data, key=lambda x: x.get('views', 0), reverse=True):
                    url = video.get('video_url') or video.get('url')
                    if url:
                        video_urls.append(url)
            
            # 2. Scrape popular hashtags (2 credits)
            hashtags_data = await self.scrape_popular_hashtags()
            if hashtags_data:
                hashtag_count = self.save_hashtags(hashtags_data)
                total_records += hashtag_count
            
            # 3. Scrape popular creators (2 credits)
            creators_data = await self.scrape_popular_creators()
            creator_handles = []
            if creators_data:
                creator_handles = [c.get('handle', '').replace('@', '') for c in creators_data if c.get('handle')]
            
            # 4. Scrape profile details for top 10 creators (10 credits)
            if creator_handles:
                profiles_data = await self.scrape_profile_details(creator_handles)
                if profiles_data:
                    profile_count = self.save_profiles(profiles_data)
                    total_records += profile_count
            
            # 5. Scrape user posts for same 10 creators (10 credits)
            if creator_handles:
                posts_data = await self.scrape_user_posts(creator_handles)
                # Combine with videos_data for transcript processing
                if posts_data:
                    videos_data.extend(posts_data)
            
            # 6. Scrape video transcripts for top 40 videos (40 credits)
            if video_urls:
                transcripts_data = await self.scrape_video_transcripts(video_urls)
                if transcripts_data:
                    transcript_count = self.save_transcripts(transcripts_data, videos_data)
                    total_records += transcript_count
            
            # 7. Scrape popular music (1 credit)
            songs_data = await self.scrape_popular_music()
            if songs_data:
                song_count = self.save_songs(songs_data)
                total_records += song_count
            
            # Update scrape job
            self.scrape_job.records_collected = total_records
            self.update_scrape_job("completed")
            
            logger.info("=" * 60)
            logger.info("✅ Comprehensive scrape completed successfully!")
            logger.info(f"📊 Total records collected: {total_records}")
            logger.info(f"💳 Credits used: {self.scrape_job.credits_used}")
            logger.info(f"💰 Credits remaining: {self.credits_remaining}")
            
        except Exception as e:
            logger.error(f"❌ Scrape failed: {e}")
            self.update_scrape_job("failed", str(e))
            raise

async def main():
    """Main scraper execution"""
    if not os.getenv("SCRAPE_CREATORS_API_KEY") or os.getenv("SCRAPE_CREATORS_API_KEY") == "your_key_here":
        print("❌ Please set SCRAPE_CREATORS_API_KEY in .env file")
        return
    
    async with TikTokScraper() as scraper:
        await scraper.run_comprehensive_scrape()

if __name__ == "__main__":
    asyncio.run(main())