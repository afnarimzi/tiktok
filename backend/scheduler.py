"""
APScheduler for automated TikTok data scraping
Runs weekly scraping jobs automatically
"""
import os
import asyncio
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.executors.pool import ThreadPoolExecutor
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from database import SessionLocal
from models import ScrapeJob
from scraper import TikTokScraper
from logger import logger

load_dotenv()

class ScrapingScheduler:
    """Manages automated scraping schedule"""
    
    def __init__(self):
        self.scheduler = None
        self.enabled = os.getenv("SCHEDULER_ENABLED", "true").lower() == "true"
        
    def start(self):
        """Start the scheduler"""
        if not self.enabled:
            logger.info("Scheduler disabled via SCHEDULER_ENABLED=false")
            return
        
        if self.scheduler and self.scheduler.running:
            logger.warning("Scheduler already running")
            return
        
        # Configure scheduler
        executors = {
            'default': ThreadPoolExecutor(max_workers=1)
        }
        
        job_defaults = {
            'coalesce': True,  # Combine multiple pending executions
            'max_instances': 1,  # Only one scraping job at a time
            'misfire_grace_time': 3600  # 1 hour grace period
        }
        
        self.scheduler = BackgroundScheduler(
            executors=executors,
            job_defaults=job_defaults,
            timezone='UTC'
        )
        
        # Schedule weekly scraping every Monday at 6:00 AM UTC
        self.scheduler.add_job(
            func=self.run_scheduled_scrape,
            trigger=CronTrigger(
                day_of_week='mon',  # Monday
                hour=6,             # 6 AM
                minute=0,           # :00
                timezone='UTC'
            ),
            id='weekly_tiktok_scrape',
            name='Weekly TikTok Data Scrape',
            replace_existing=True
        )
        
        self.scheduler.start()
        logger.info("✅ Scraping scheduler started - Weekly scrapes every Monday at 6:00 AM UTC")
        
        # Log next run time
        next_run = self.get_next_run_time()
        if next_run:
            logger.info(f"📅 Next scheduled scrape: {next_run}")
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler and self.scheduler.running:
            self.scheduler.shutdown(wait=True)
            logger.info("Scheduler stopped")
    
    def run_scheduled_scrape(self):
        """Execute scheduled scrape (runs in thread)"""
        logger.info("🕐 Starting scheduled TikTok scrape")
        
        try:
            # Run async scraper in thread
            asyncio.run(self._async_scrape())
        except Exception as e:
            logger.error(f"Scheduled scrape failed: {e}")
    
    async def _async_scrape(self):
        """Async wrapper for scraper"""
        async with TikTokScraper() as scraper:
            await scraper.run_comprehensive_scrape()
    
    def trigger_manual_scrape(self) -> dict:
        """Trigger manual scrape immediately"""
        try:
            if not self.scheduler:
                return {"error": "Scheduler not initialized"}
            
            # Check if scrape is already running
            db = SessionLocal()
            running_job = db.query(ScrapeJob).filter(
                ScrapeJob.status == "running"
            ).first()
            db.close()
            
            if running_job:
                return {
                    "error": "Scrape already running",
                    "job_id": running_job.id,
                    "started_at": running_job.started_at.isoformat()
                }
            
            # Add one-time job
            job = self.scheduler.add_job(
                func=self.run_scheduled_scrape,
                trigger='date',  # Run once immediately
                id=f'manual_scrape_{int(datetime.utcnow().timestamp())}',
                name='Manual TikTok Scrape'
            )
            
            logger.info("Manual scrape triggered")
            return {
                "success": True,
                "message": "Manual scrape triggered",
                "job_id": job.id
            }
            
        except Exception as e:
            logger.error(f"Failed to trigger manual scrape: {e}")
            return {"error": str(e)}
    
    def get_status(self) -> dict:
        """Get scheduler status"""
        try:
            if not self.scheduler:
                return {
                    "enabled": self.enabled,
                    "running": False,
                    "message": "Scheduler not initialized"
                }
            
            # Get job info
            job = self.scheduler.get_job('weekly_tiktok_scrape')
            next_run = job.next_run_time if job else None
            
            # Get last scrape info
            db = SessionLocal()
            last_job = db.query(ScrapeJob).order_by(
                ScrapeJob.completed_at.desc()
            ).first()
            db.close()
            
            return {
                "enabled": self.enabled,
                "running": self.scheduler.running,
                "next_run": next_run.isoformat() if next_run else None,
                "last_run": last_job.completed_at.isoformat() if last_job and last_job.completed_at else None,
                "last_status": last_job.status if last_job else None,
                "last_records": last_job.records_collected if last_job else 0,
                "last_credits": last_job.credits_used if last_job else 0
            }
            
        except Exception as e:
            logger.error(f"Error getting scheduler status: {e}")
            return {"error": str(e)}
    
    def get_next_run_time(self) -> datetime:
        """Get next scheduled run time"""
        if not self.scheduler:
            return None
        
        job = self.scheduler.get_job('weekly_tiktok_scrape')
        return job.next_run_time if job else None
    
    def list_jobs(self) -> list:
        """List all scheduled jobs"""
        if not self.scheduler:
            return []
        
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            })
        
        return jobs

# Global scheduler instance
scheduler_instance = ScrapingScheduler()

def start_scheduler():
    """Start the global scheduler"""
    scheduler_instance.start()

def stop_scheduler():
    """Stop the global scheduler"""
    scheduler_instance.stop()

def get_scheduler_status():
    """Get scheduler status"""
    return scheduler_instance.get_status()

def trigger_manual_scrape():
    """Trigger manual scrape"""
    return scheduler_instance.trigger_manual_scrape()

if __name__ == "__main__":
    # Test scheduler
    import time
    
    print("Testing scheduler...")
    scheduler = ScrapingScheduler()
    scheduler.start()
    
    print("Scheduler status:", scheduler.get_status())
    print("Next run:", scheduler.get_next_run_time())
    
    # Keep running for a bit
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        pass
    finally:
        scheduler.stop()
        print("Scheduler stopped")