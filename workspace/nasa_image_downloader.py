#!/usr/bin/env python3
"""
NASA APOD (Astronomy Picture of the Day) Image Downloader
Fetches the daily space image from NASA and saves it locally.
"""

import os
import sys
import requests
from datetime import datetime
from pathlib import Path


# NASA APOD API endpoint
NASA_APOD_URL = "https://api.nasa.gov/planetary/apod"

# Demo API key provided by NASA (works for basic usage)
# For production, get your own key at: https://api.nasa.gov/
DEFAULT_API_KEY = "DEMO_KEY"


def get_apod_data(api_key: str = DEFAULT_API_KEY, date: str = None) -> dict:
    """
    Fetch APOD data from NASA API.
    
    Args:
        api_key: NASA API key (DEMO_KEY works for basic usage)
        date: Optional date in YYYY-MM-DD format
    
    Returns:
        Dictionary containing APOD data
    """
    params = {"api_key": api_key}
    if date:
        params["date"] = date
    
    response = requests.get(NASA_APOD_URL, params=params, timeout=10)
    response.raise_for_status()
    return response.json()


def download_image(image_url: str, save_path: Path) -> bool:
    """
    Download an image from a URL and save it locally.
    
    Args:
        image_url: URL of the image to download
        save_path: Local path to save the image
    
    Returns:
        True if successful, False otherwise
    """
    try:
        response = requests.get(image_url, stream=True, timeout=30)
        response.raise_for_status()
        
        # Create directory if it doesn't exist
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print(f"✓ Image saved to: {save_path}")
        return True
    
    except requests.RequestException as e:
        print(f"✗ Failed to download image: {e}")
        return False


def get_file_extension(url: str, content_type: str = None) -> str:
    """Extract file extension from URL or content-type."""
    # Try to get from URL
    if "." in url.split("/")[-1]:
        ext = url.split(".")[-1].split("?")[0].lower()
        if ext in ["jpg", "jpeg", "png", "gif", "webp"]:
            return f".{ext}"
    
    # Fallback to content-type
    if content_type:
        type_map = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/gif": ".gif",
            "image/webp": ".webp",
        }
        return type_map.get(content_type, ".jpg")
    
    return ".jpg"


def main():
    print("=" * 50)
    print("NASA APOD Image Downloader")
    print("=" * 50)
    
    # Allow custom API key via environment variable
    api_key = os.environ.get("NASA_API_KEY", DEFAULT_API_KEY)
    
    # Allow custom date via command line argument
    date = sys.argv[1] if len(sys.argv) > 1 else None
    if date:
        print(f"Fetching APOD for date: {date}")
    else:
        print("Fetching today's APOD...")
    
    try:
        # Get APOD data
        data = get_apod_data(api_key, date)
        
        # Check if it's an image (not a video)
        if data.get("media_type") != "image":
            print(f"✗ Today's APOD is a {data.get('media_type')}, not an image.")
            if "url" in data:
                print(f"  Video URL: {data['url']}")
            return 1
        
        # Display info
        print(f"\nTitle: {data.get('title', 'Unknown')}")
        print(f"Date: {data.get('date', 'Unknown')}")
        print(f"Explanation: {data.get('explanation', 'No description')[:200]}...")
        
        # Get image URL (prefer hdurl for high-res)
        image_url = data.get("hdurl") or data.get("url")
        if not image_url:
            print("✗ No image URL found in response")
            return 1
        
        print(f"\nDownloading from: {image_url}")
        
        # Generate filename
        date_str = data.get("date", datetime.now().strftime("%Y-%m-%d"))
        title_slug = "".join(c for c in data.get("title", "apod") if c.isalnum() or c in " -_")[:50]
        ext = get_file_extension(image_url)
        filename = f"{date_str}_{title_slug}{ext}"
        
        # Save to ~/Pictures/NASA_APOD or current directory
        save_dir = Path.home() / "Pictures" / "NASA_APOD"
        save_path = save_dir / filename
        
        # Download
        if download_image(image_url, save_path):
            print(f"\n✓ Success! Image saved to: {save_path}")
            print(f"  File size: {save_path.stat().st_size / 1024:.1f} KB")
        else:
            return 1
            
    except requests.HTTPError as e:
        if e.response.status_code == 400:
            print("✗ Invalid date format. Use YYYY-MM-DD")
        else:
            print(f"✗ HTTP Error: {e}")
        return 1
    except requests.ConnectionError:
        print("✗ Network error. Check your internet connection.")
        return 1
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())