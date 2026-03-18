#!/usr/bin/env python3
"""
Convert HEIF images to JPEG format for browser compatibility
"""
import os
import subprocess
from pathlib import Path

def convert_heif_to_jpeg():
    """Convert HEIF video thumbnails to JPEG format"""
    images_dir = Path("static/images")
    
    if not images_dir.exists():
        print("❌ Images directory not found")
        return
    
    converted_count = 0
    
    for image_file in images_dir.glob("video_*"):
        if image_file.is_file():
            # Check if it's a HEIF file
            result = subprocess.run(['file', str(image_file)], 
                                  capture_output=True, text=True)
            
            if 'HEIF' in result.stdout:
                print(f"Converting {image_file.name} from HEIF to JPEG...")
                
                # Create JPEG version
                jpeg_file = image_file.with_suffix('.jpg')
                
                try:
                    # Try using ImageMagick convert
                    subprocess.run(['convert', str(image_file), str(jpeg_file)], 
                                 check=True, capture_output=True)
                    
                    # Replace original with JPEG version
                    os.replace(jpeg_file, image_file)
                    converted_count += 1
                    print(f"✅ Converted {image_file.name}")
                    
                except subprocess.CalledProcessError:
                    print(f"❌ Failed to convert {image_file.name}")
                except FileNotFoundError:
                    print("❌ ImageMagick 'convert' command not found")
                    print("   Please install ImageMagick: sudo apt install imagemagick")
                    return
    
    print(f"✅ Converted {converted_count} HEIF images to JPEG")

if __name__ == "__main__":
    convert_heif_to_jpeg()