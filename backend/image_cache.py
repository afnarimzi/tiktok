"""
Image caching system for TikTok Analytics Dashboard
Downloads and stores images locally from TikTok CDN URLs
"""
import os
import uuid
import httpx
import asyncio
from datetime import datetime
from typing import Optional
from pathlib import Path
from logger import logger

# Ensure static images directory exists
IMAGES_DIR = Path("static/images")
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

class ImageCache:
    """Handles downloading and caching of images locally"""
    
    @staticmethod
    async def download_image(url: str, filename: Optional[str] = None) -> Optional[str]:
        """
        Download image from URL and save locally
        Returns local path or None if failed
        """
        if not url or not url.startswith(('http://', 'https://')):
            logger.warning(f"Invalid image URL: {url}")
            return None
        
        try:
            # Generate unique filename if not provided
            if not filename:
                file_extension = url.split('.')[-1].split('?')[0]  # Remove query params
                if file_extension not in ['jpg', 'jpeg', 'png', 'webp', 'gif']:
                    file_extension = 'jpg'
                filename = f"{uuid.uuid4().hex}.{file_extension}"
            
            local_path = IMAGES_DIR / filename
            
            # Skip if already exists
            if local_path.exists():
                return f"/static/images/{filename}"
            
            # Download image
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                # Check content type
                content_type = response.headers.get('content-type', '')
                if not content_type.startswith('image/'):
                    logger.warning(f"URL does not return image content: {url}")
                    return None
                
                # Save to file
                with open(local_path, 'wb') as f:
                    f.write(response.content)
                
                logger.info(f"Image cached: {url} -> {filename}")
                return f"/static/images/{filename}"
                
        except httpx.TimeoutException:
            logger.warning(f"Timeout downloading image: {url}")
            return None
        except httpx.HTTPStatusError as e:
            logger.warning(f"HTTP error downloading image {url}: {e.response.status_code}")
            return None
        except Exception as e:
            logger.error(f"Error downloading image {url}: {e}")
            return None
    
    @staticmethod
    def download_image_sync(url: str, filename: Optional[str] = None) -> Optional[str]:
        """Synchronous wrapper for download_image"""
        try:
            return asyncio.run(ImageCache.download_image(url, filename))
        except Exception as e:
            logger.error(f"Error in sync image download: {e}")
            return None
    
    @staticmethod
    async def download_multiple_images(urls: list) -> dict:
        """Download multiple images concurrently"""
        tasks = []
        for url in urls:
            if url:
                task = ImageCache.download_image(url)
                tasks.append((url, task))
        
        results = {}
        if tasks:
            completed_tasks = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)
            
            for (url, _), result in zip(tasks, completed_tasks):
                if isinstance(result, Exception):
                    logger.error(f"Error downloading {url}: {result}")
                    results[url] = None
                else:
                    results[url] = result
        
        return results
    
    @staticmethod
    def get_cached_image_count() -> int:
        """Get count of cached images"""
        try:
            return len([f for f in IMAGES_DIR.iterdir() if f.is_file()])
        except Exception:
            return 0
    
    @staticmethod
    def cleanup_old_images(days_old: int = 30):
        """Remove images older than specified days"""
        try:
            cutoff_time = datetime.now().timestamp() - (days_old * 24 * 60 * 60)
            removed_count = 0
            
            for image_file in IMAGES_DIR.iterdir():
                if image_file.is_file() and image_file.stat().st_mtime < cutoff_time:
                    image_file.unlink()
                    removed_count += 1
            
            logger.info(f"Cleaned up {removed_count} old images")
            return removed_count
        except Exception as e:
            logger.error(f"Error cleaning up images: {e}")
            return 0

if __name__ == "__main__":
    # Test image caching
    import asyncio
    
    async def test_cache():
        # Test with a sample image URL
        test_url = "https://picsum.photos/200/200"
        result = await ImageCache.download_image(test_url)
        print(f"Downloaded: {result}")
        
        # Test multiple downloads
        urls = [
            "https://picsum.photos/200/200",
            "https://picsum.photos/300/300",
            "https://picsum.photos/400/400"
        ]
        results = await ImageCache.download_multiple_images(urls)
        print(f"Multiple downloads: {results}")
    
    asyncio.run(test_cache())