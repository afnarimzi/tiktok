"""
Data Export System for TikTok Analytics Dashboard
CSV, Excel, and PDF export functionality
"""
import io
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from sqlalchemy.orm import Session
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from models import Profile, Transcript, TrendingHashtag, TrendingSong
from logger import logger, log_export_event
from analysis import get_analytics_engine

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
    
    def export_profiles_csv(self) -> bytes:
        """Export profile data as CSV"""
        try:
            profiles = self.db.query(Profile).all()
            
            data = []
            for p in profiles:
                data.append({
                    'Handle': f"@{p.handle}",
                    'Display Name': p.display_name or '',
                    'Followers': p.follower_count,
                    'Following': p.following_count,
                    'Total Likes': p.likes_count,
                    'Video Count': p.video_count,
                    'Verified': 'Yes' if p.verified else 'No',
                    'Bio': p.bio or '',
                    'Scraped At': p.scraped_at.isoformat()
                })
            
            df = pd.DataFrame(data)
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            
            logger.info(f"Exported {len(data)} profiles to CSV")
            return csv_buffer.getvalue().encode('utf-8')
            
        except Exception as e:
            logger.error(f"Error exporting profiles CSV: {e}")
            raise
    
    def export_analytics_pdf(self) -> bytes:
        """Export comprehensive analytics report as PDF"""
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            story.append(Paragraph("TikTok Analytics Report", title_style))
            story.append(Spacer(1, 20))
            
            # Report metadata
            report_date = datetime.utcnow().strftime("%B %d, %Y at %I:%M %p UTC")
            story.append(Paragraph(f"Generated on: {report_date}", styles['Normal']))
            story.append(Spacer(1, 20))
            
            # Get analytics data
            analytics = get_analytics_engine(self.db)
            summary = analytics.get_weekly_summary()
            
            # Executive Summary
            story.append(Paragraph("Executive Summary", styles['Heading2']))
            summary_data = [
                ['Metric', 'Value'],
                ['Total Videos', f"{summary['total_videos']:,}"],
                ['Total Creators', f"{summary['total_creators']:,}"],
                ['Total Views', f"{summary['total_views']:,}"],
                ['Average Engagement Rate', f"{summary['avg_engagement_rate']:.2f}%"],
                ['Top Hashtag', summary['top_hashtag']],
                ['Best Posting Time', summary['best_posting_hour']]
            ]
            
            summary_table = Table(summary_data)
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(summary_table)
            story.append(Spacer(1, 30))
            
            # Top Hashtags
            story.append(Paragraph("Top Trending Hashtags", styles['Heading2']))
            hashtags = self.db.query(TrendingHashtag).order_by(
                TrendingHashtag.video_count.desc()
            ).limit(10).all()
            
            hashtag_data = [['Rank', 'Hashtag', 'Video Count', 'View Count']]
            for i, hashtag in enumerate(hashtags, 1):
                hashtag_data.append([
                    str(i),
                    f"#{hashtag.hashtag}",
                    f"{hashtag.video_count:,}",
                    f"{hashtag.view_count:,}"
                ])
            
            hashtag_table = Table(hashtag_data)
            hashtag_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(hashtag_table)
            story.append(Spacer(1, 30))
            
            # Top Creators
            story.append(Paragraph("Top Creators by Followers", styles['Heading2']))
            creators = self.db.query(Profile).order_by(
                Profile.follower_count.desc()
            ).limit(10).all()
            
            creator_data = [['Rank', 'Handle', 'Display Name', 'Followers', 'Videos']]
            for i, creator in enumerate(creators, 1):
                creator_data.append([
                    str(i),
                    f"@{creator.handle}",
                    creator.display_name or 'N/A',
                    f"{creator.follower_count:,}",
                    f"{creator.video_count:,}"
                ])
            
            creator_table = Table(creator_data)
            creator_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(creator_table)
            story.append(PageBreak())
            
            # Engagement Analysis
            story.append(Paragraph("Engagement Analysis", styles['Heading2']))
            
            # Get top performing videos
            top_videos = self.db.query(Transcript).filter(
                Transcript.engagement_rate > 0
            ).order_by(Transcript.engagement_rate.desc()).limit(10).all()
            
            if top_videos:
                story.append(Paragraph("Top Performing Videos by Engagement", styles['Heading3']))
                video_data = [['Rank', 'Author', 'Engagement Rate', 'Views', 'Likes']]
                for i, video in enumerate(top_videos, 1):
                    video_data.append([
                        str(i),
                        f"@{video.author_handle}" if video.author_handle else 'N/A',
                        f"{video.engagement_rate:.2f}%",
                        f"{video.views:,}",
                        f"{video.likes:,}"
                    ])
                
                video_table = Table(video_data)
                video_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                story.append(video_table)
            
            story.append(Spacer(1, 30))
            
            # Footer
            story.append(Paragraph("Report generated by TikTok Analytics Dashboard", styles['Normal']))
            story.append(Paragraph("For internal use only - Confidential", styles['Normal']))
            
            # Build PDF
            doc.build(story)
            pdf_data = buffer.getvalue()
            buffer.close()
            
            logger.info("Generated analytics PDF report")
            return pdf_data
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {e}")
            raise
    
    def export_hashtags_csv(self) -> bytes:
        """Export hashtag data as CSV"""
        try:
            hashtags = self.db.query(TrendingHashtag).order_by(
                TrendingHashtag.video_count.desc()
            ).all()
            
            data = []
            for h in hashtags:
                data.append({
                    'Hashtag': f"#{h.hashtag}",
                    'Video Count': h.video_count,
                    'View Count': h.view_count,
                    'Period (Days)': h.period,
                    'Country': h.country,
                    'Newly Trending': 'Yes' if h.is_newly_trending else 'No',
                    'Scraped At': h.scraped_at.isoformat()
                })
            
            df = pd.DataFrame(data)
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            
            logger.info(f"Exported {len(data)} hashtags to CSV")
            return csv_buffer.getvalue().encode('utf-8')
            
        except Exception as e:
            logger.error(f"Error exporting hashtags CSV: {e}")
            raise

# Export utility functions
def create_exporter(db: Session) -> TikTokExporter:
    """Create exporter instance"""
    return TikTokExporter(db)

def log_export_activity(export_type: str, format_type: str, rows: int, user_id: int = None):
    """Log export activity"""
    log_export_event(f"{export_type}_{format_type}", rows, user_id)