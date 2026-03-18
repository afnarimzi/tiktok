#!/usr/bin/env python3
"""
Test Scrape Creators API Connection
Quick test to verify API key works before full scrape
"""
import os
import asyncio
import httpx
from dotenv import load_dotenv

load_dotenv()

async def test_api_connection():
    """Test if API key works with a simple call"""
    api_key = os.getenv("SCRAPE_CREATORS_API_KEY")
    
    if not api_key or api_key == "your_actual_api_key_here":
        print("❌ Please set your real API key in backend/.env file")
        print("   SCRAPE_CREATORS_API_KEY=your_real_key_here")
        return False
    
    print(f"🔑 Testing API key: {api_key[:10]}...")
    
    headers = {"x-api-key": api_key}
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # Test with a simple endpoint
            response = await client.get(
                "https://api.scrapecreators.com/v1/tiktok/profile",
                headers=headers,
                params={"handle": "charlidamelio"}
            )
            
            if response.status_code == 200:
                data = response.json()
                print("✅ API connection successful!")
                print(f"📊 Credits remaining: {data.get('credits_remaining', 'Unknown')}")
                print(f"👤 Profile found: {data.get('data', {}).get('display_name', 'Unknown')}")
                return True
            elif response.status_code == 401:
                print("❌ Invalid API key - please check your key")
                return False
            elif response.status_code == 402:
                print("❌ Insufficient credits - please add credits to your account")
                return False
            else:
                print(f"❌ API error: {response.status_code} - {response.text}")
                return False
                
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_api_connection())