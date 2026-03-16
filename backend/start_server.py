#!/usr/bin/env python3
"""
Server Startup Script
Starts the TikTok Analytics Dashboard backend server
"""
import uvicorn
import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("🚀 Starting TikTok Analytics Dashboard Backend")
    print("=" * 50)
    print("📊 API Documentation: http://localhost:8000/docs")
    print("🔍 Health Check: http://localhost:8000/health")
    print("👥 Demo Users:")
    print("   admin@demo.com / Demo@1234 (admin)")
    print("   analyst@demo.com / Demo@1234 (analyst)")
    print("   viewer@demo.com / Demo@1234 (viewer)")
    print("=" * 50)
    
    # Start the server
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Disable reload to avoid warnings
        log_level="info"
    )