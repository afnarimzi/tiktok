"""
Data Export System for TikTok Analytics Dashboard
CSV, Excel, and PDF export functionality
"""
import io
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from sqlalchemy.orm import Session

from models import Profile, Transcript
from logger import logger, log_export_event

class TikTokExporter:
    """Handles all data export operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def export_videos_csv(self) -> bytes:
        """Export video/transcript data as CSV"""
        try:
            transcripts = self.db.query(Transcript).all()
            
            data = []
            for t in transcripts:
                data.append({
                    'Video ID': t.video_id,
                    'Author Handle': f"@{t.author_handle}" if t.author_handle else '',
                    'Description': t.description or '',
                    'Transcript Preview': (t.transcript_text[:100] + '...') if t.transcript_text else '',
                    'Word Count': t.word_count,
                    'Likes': t.likes,
                    'Views': t.views,
                    'Comments': t.comments,
                    'Shares': t.shares,
                    'Engagement Rate': f"{t.engagement_rate:.2f}%",
                    'Posted At': t.posted_at.isoformat() if t.posted_at else '',
                    'Scraped At': t.scraped_at.isoformat()
                })
            
            df = pd.DataFrame(data)
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            
            logger.info(f"Exported {len(data)} videos to CSV")
            return csv_buffer.getvalue().encode('utf-8')
            
        except Exception as e:
            logger.error(f"Error exporting videos CSV: {e}")
            raise

# Export utility functions
def create_exporter(db: Session) -> TikTokExporter:
    """Create exporter instance"""
    return TikTokExporter(db)

def log_export_activity(export_type: str, format_type: str, rows: int, user_id: int = None):
    """Log export activity"""
    log_export_event(f"{export_type}_{format_type}", rows, user_id)