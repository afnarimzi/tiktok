"""
Analytics Engine for TikTok Dashboard
All analytical computations and business intelligence
"""
import re
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from collections import Counter, defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_

from models import Profile, Transcript, TrendingHashtag, TrendingSong
from logger import logger

class TikTokAnalytics:
    """Main analytics engine for TikTok data"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_best_post_times(self) -> List[List[float]]:
        """
        Generate 7x24 heatmap matrix of best posting times
        Returns: 7 rows (Mon-Sun) x 24 cols (0-23h) with avg views
        """
        try:
            # Get all transcripts with posted_at data
            transcripts = self.db.query(Transcript).filter(
                Transcript.posted_at.isnot(None),
                Transcript.views > 0
            ).all()
            
            if not transcripts:
                # Return empty heatmap if no data
                return [[0.0 for _ in range(24)] for _ in range(7)]
            
            # Initialize heatmap: [day_of_week][hour] = [views_list]
            heatmap_data = [[[] for _ in range(24)] for _ in range(7)]
            
            for transcript in transcripts:
                if transcript.posted_at:
                    # Get day of week (0=Monday, 6=Sunday)
                    day_of_week = transcript.posted_at.weekday()
                    hour = transcript.posted_at.hour
                    
                    heatmap_data[day_of_week][hour].append(transcript.views)
            
            # Calculate averages
            heatmap = []
            for day in range(7):
                day_data = []
                for hour in range(24):
                    views_list = heatmap_data[day][hour]
                    avg_views = sum(views_list) / len(views_list) if views_list else 0
                    day_data.append(round(avg_views, 0))
                heatmap.append(day_data)
            
            logger.info("Generated best post times heatmap")
            return heatmap
            
        except Exception as e:
            logger.error(f"Error generating best post times: {e}")
            return [[0.0 for _ in range(24)] for _ in range(7)]
    
    def get_weekly_summary(self) -> Dict[str, Any]:
        """Get comprehensive weekly summary statistics"""
        try:
            # Basic counts
            total_videos = self.db.query(Transcript).count()
            total_creators = self.db.query(Profile).count()
            
            # Total views and engagement
            view_stats = self.db.query(
                func.sum(Transcript.views).label('total_views'),
                func.avg(Transcript.engagement_rate).label('avg_engagement')
            ).first()
            
            total_views = view_stats.total_views or 0
            avg_engagement = round(view_stats.avg_engagement, 2) if view_stats.avg_engagement else 0
            
            # Top hashtag
            top_hashtag = self.db.query(TrendingHashtag).order_by(
                desc(TrendingHashtag.video_count)
            ).first()
            
            # Best posting hour (from heatmap)
            heatmap = self.get_best_post_times()
            best_hour = self._find_best_hour(heatmap)
            
            summary = {
                "total_videos": total_videos,
                "total_creators": total_creators,
                "total_views": int(total_views),
                "avg_engagement_rate": avg_engagement,
                "top_hashtag": f"#{top_hashtag.hashtag}" if top_hashtag else "#viral",
                "best_posting_hour": best_hour,
                "generated_at": datetime.utcnow().isoformat()
            }
            
            logger.info("Generated weekly summary")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating weekly summary: {e}")
            return {
                "total_videos": 0,
                "total_creators": 0,
                "total_views": 0,
                "avg_engagement_rate": 0.0,
                "top_hashtag": "#viral",
                "best_posting_hour": "8:00 PM",
                "generated_at": datetime.utcnow().isoformat()
            }
    
    def extract_keywords(self, transcripts: List[Transcript], limit: int = 50) -> List[Dict[str, Any]]:
        """Extract and analyze keywords from transcripts"""
        try:
            stop_words = {
                'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
                'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
                'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had'
            }
            
            all_words = []
            total_transcripts = len(transcripts)
            
            for transcript in transcripts:
                if transcript.transcript_text:
                    text = re.sub(r'[^\w\s]', ' ', transcript.transcript_text.lower())
                    words = [w.strip() for w in text.split() if len(w.strip()) > 2]
                    filtered_words = [w for w in words if w not in stop_words and not w.isdigit()]
                    all_words.extend(filtered_words)
            
            if not all_words:
                return []
            
            word_counts = Counter(all_words)
            total_words = len(all_words)
            
            keywords = []
            for word, count in word_counts.most_common(limit):
                keywords.append({
                    "word": word,
                    "count": count,
                    "percentage": round((count / total_words) * 100, 2),
                    "frequency_per_video": round(count / total_transcripts, 2)
                })
            
            return keywords
        except Exception as e:
            logger.error(f"Error extracting keywords: {e}")
            return []
    
    def extract_bigrams(self, transcripts: List[Transcript], limit: int = 20) -> List[Dict[str, Any]]:
        """Extract common two-word phrases (bigrams)"""
        try:
            bigrams = []
            for transcript in transcripts:
                if transcript.transcript_text:
                    text = re.sub(r'[^\w\s]', ' ', transcript.transcript_text.lower())
                    words = [w.strip() for w in text.split() if len(w.strip()) > 2]
                    for i in range(len(words) - 1):
                        bigram = f"{words[i]} {words[i+1]}"
                        bigrams.append(bigram)
            
            if not bigrams:
                return []
            
            bigram_counts = Counter(bigrams)
            result = []
            for bigram, count in bigram_counts.most_common(limit):
                result.append({
                    "phrase": bigram,
                    "count": count,
                    "percentage": round((count / len(bigrams)) * 100, 2)
                })
            return result
        except Exception as e:
            logger.error(f"Error extracting bigrams: {e}")
            return []
    
    def analyze_sentiment(self, transcripts: List[Transcript]) -> Dict[str, int]:
        """Basic sentiment analysis using keyword matching"""
        try:
            positive_words = {'love', 'amazing', 'awesome', 'great', 'fantastic', 'wonderful', 'excellent'}
            negative_words = {'hate', 'terrible', 'awful', 'horrible', 'disgusting', 'worst', 'bad'}
            
            sentiment_counts = {"positive": 0, "neutral": 0, "negative": 0}
            
            for transcript in transcripts:
                if transcript.transcript_text:
                    text = transcript.transcript_text.lower()
                    words = set(re.findall(r'\b\w+\b', text))
                    
                    positive_score = len(words.intersection(positive_words))
                    negative_score = len(words.intersection(negative_words))
                    
                    if positive_score > negative_score:
                        sentiment_counts["positive"] += 1
                    elif negative_score > positive_score:
                        sentiment_counts["negative"] += 1
                    else:
                        sentiment_counts["neutral"] += 1
            
            return sentiment_counts
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {"positive": 0, "neutral": 0, "negative": 0}
    
    def _find_best_hour(self, heatmap: List[List[float]]) -> str:
        """Find the hour with highest average views from heatmap"""
        try:
            max_views = 0
            best_day = 0
            best_hour = 20  # Default to 8 PM
            
            days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            
            for day_idx, day_data in enumerate(heatmap):
                for hour_idx, views in enumerate(day_data):
                    if views > max_views:
                        max_views = views
                        best_day = day_idx
                        best_hour = hour_idx
            
            # Format hour
            if best_hour == 0:
                hour_str = "12:00 AM"
            elif best_hour < 12:
                hour_str = f"{best_hour}:00 AM"
            elif best_hour == 12:
                hour_str = "12:00 PM"
            else:
                hour_str = f"{best_hour - 12}:00 PM"
            
            return f"{days[best_day]} {hour_str}"
        except Exception as e:
            logger.error(f"Error finding best hour: {e}")
            return "Wednesday 8:00 PM"

# Convenience functions for API endpoints
def get_analytics_engine(db: Session) -> TikTokAnalytics:
    """Get analytics engine instance"""
    return TikTokAnalytics(db)