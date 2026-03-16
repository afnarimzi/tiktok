"""
Structured logging setup for TikTok Analytics Dashboard
JSON formatted logs with rotation
"""
import logging
import logging.handlers
import json
import os
from datetime import datetime
from typing import Dict, Any

# Create logs directory
os.makedirs("logs", exist_ok=True)

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add extra fields if present
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'ip_address'):
            log_entry['ip_address'] = record.ip_address
        if hasattr(record, 'action'):
            log_entry['action'] = record.action
        if hasattr(record, 'credits_used'):
            log_entry['credits_used'] = record.credits_used
        if hasattr(record, 'duration'):
            log_entry['duration'] = record.duration
        if hasattr(record, 'status_code'):
            log_entry['status_code'] = record.status_code
            
        return json.dumps(log_entry)

def setup_logger(name: str = "tiktok_dashboard") -> logging.Logger:
    """Setup structured logger with file rotation"""
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # File handler with rotation (10MB max, keep 5 files)
    file_handler = logging.handlers.RotatingFileHandler(
        "logs/app.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setFormatter(JSONFormatter())
    
    # Console handler for development
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger

# Global logger instance
logger = setup_logger()

def log_api_request(method: str, path: str, user_id: int = None, 
                   ip_address: str = None, duration: float = None, 
                   status_code: int = None):
    """Log API request with structured data"""
    logger.info(
        f"API Request: {method} {path}",
        extra={
            "action": "api_request",
            "user_id": user_id,
            "ip_address": ip_address,
            "duration": duration,
            "status_code": status_code
        }
    )

def log_scrape_event(endpoint: str, credits_used: int, records_saved: int, 
                    duration: float = None, status: str = "success"):
    """Log scraping events"""
    logger.info(
        f"Scrape Event: {endpoint} - {records_saved} records",
        extra={
            "action": "scrape_event",
            "credits_used": credits_used,
            "duration": duration,
            "status": status
        }
    )

def log_auth_event(action: str, user_id: int = None, ip_address: str = None, 
                  status: str = "success"):
    """Log authentication events"""
    logger.info(
        f"Auth Event: {action}",
        extra={
            "action": f"auth_{action}",
            "user_id": user_id,
            "ip_address": ip_address,
            "status": status
        }
    )

def log_export_event(export_type: str, rows_exported: int, user_id: int = None):
    """Log data export events"""
    logger.info(
        f"Export Event: {export_type} - {rows_exported} rows",
        extra={
            "action": "export_event",
            "user_id": user_id,
            "rows_exported": rows_exported
        }
    )

def log_audit_event(action: str, user_id: int = None, resource: str = None,
                   ip_address: str = None, status: str = "success"):
    """Log audit events to database and file"""
    from database import SessionLocal
    from models import AuditLog
    
    try:
        # Log to file first
        logger.info(
            f"Audit Event: {action}",
            extra={
                "action": f"audit_{action}",
                "user_id": user_id,
                "ip_address": ip_address,
                "status": status
            }
        )
        
        # Log to database
        db = SessionLocal()
        audit_log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            ip_address=ip_address,
            status=status
        )
        db.add(audit_log)
        db.commit()
        db.close()
        
    except Exception as e:
        logger.error(f"Failed to log audit event: {e}")

if __name__ == "__main__":
    # Test logging
    logger.info("Logger setup complete")
    log_api_request("GET", "/api/overview", user_id=1, status_code=200, duration=0.5)
    log_scrape_event("popular_videos", credits_used=3, records_saved=50, duration=30.2)
    log_auth_event("login", user_id=1, ip_address="127.0.0.1")
    log_export_event("csv", rows_exported=100, user_id=1)
    log_audit_event("admin_action", user_id=1, resource="system_config", ip_address="127.0.0.1")