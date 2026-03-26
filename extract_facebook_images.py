#!/usr/bin/env python3
"""
Extract images from Facebook posts and generate WordPress metadata
"""

import json
import os
import re
import requests
from urllib.parse import urlparse
from datetime import datetime

# Configuration
INPUT_FILE = "facebook-data-new/scraped_posts_full.json"
OUTPUT_DIR = "facebook-data-new/images"
METADATA_FILE = "facebook-data-new/image_metadata.json"

# Business context for SEO
BUSINESS_NAME = "Master Multi-Tasker - Christchurch Handyman Services"
BUSINESS_LOCATION = "Christchurch, New Zealand"
KEYWORDS = [
    "handyman",
    "christchurch",
    "home maintenance",
    "deck staining",
    "repairs",
    "shelving",
    "furniture assembly",
    "home improvement",
]


def sanitize_filename(filename):
    """Clean filename for safe filesystem use"""
    return re.sub(r"[^a-zA-Z0-9_-]", "_", filename)[:100]


def extract_images_from_posts(posts_data):
    """Extract all images from posts with their metadata"""
    images = []

    for post in posts_data:
        post_id = post.get("postId", "")
        post_text = post.get("text", "")
        post_date = post.get("time", "")
        post_url = post.get("url", "")
        likes = post.get("likes", 0)
        shares = post.get("shares", 0)
        comments = post.get("comments", 0)

        # Extract images from media array
        media = post.get("media", [])
        for idx, item in enumerate(media):
            if isinstance(item, dict) and item.get("__typename") == "Photo":
                image_uri = item.get("image", {}).get("uri", "")
                thumbnail = item.get("thumbnail", "")
                ocr_text = item.get("ocrText", "")
                photo_id = item.get("id", "")

                if image_uri:
                    images.append(
                        {
                            "post_id": post_id,
                            "photo_id": photo_id,
                            "image_url": image_uri,
                            "thumbnail": thumbnail,
                            "post_text": post_text,
                            "post_date": post_date,
                            "post_url": post_url,
                            "likes": likes,
                            "shares": shares,
                            "comments": comments,
                            "ocr_text": ocr_text,
                            "image_index": idx,
                            "width": item.get("image", {}).get("width", 0),
                            "height": item.get("image", {}).get("height", 0),
                        }
                    )

        # Also check for single media items
        if "thumbnail" in post and not media:
            if post.get("__typename") == "Photo" or "photo_image" in post:
                image_uri = post.get("photo_image", {}).get("uri", "")
                if not image_uri:
                    image_uri = post.get("thumbnail", "")

                if image_uri:
                    images.append(
                        {
                            "post_id": post_id,
                            "photo_id": post.get("id", ""),
                            "image_url": image_uri,
                            "thumbnail": post.get("thumbnail", ""),
                            "post_text": post_text,
                            "post_date": post_date,
                            "post_url": post_url,
                            "likes": likes,
                            "shares": shares,
                            "comments": comments,
                            "ocr_text": post.get("ocrText", ""),
                            "image_index": 0,
                            "width": post.get("photo_image", {}).get("width", 0),
                            "height": post.get("photo_image", {}).get("height", 0),
                        }
                    )

    return images


def generate_seo_metadata(image_data):
    """Generate SEO-optimized metadata for WordPress"""
    post_text = image_data["post_text"][:200] if image_data["post_text"] else ""
    ocr_text = (
        image_data["ocr_text"]
        if image_data["ocr_text"]
        and "No photo description" not in image_data["ocr_text"]
        else ""
    )

    # Create descriptive title
    if post_text:
        # Extract first sentence or first 8 words
        title = post_text.split(".")[0][:80]
    else:
        title = f"Handyman Work - {BUSINESS_LOCATION}"

    # Create alt text
    if ocr_text and ocr_text != "No photo description available.":
        alt_text = (
            f"{ocr_text[:100]} - Professional handyman services in {BUSINESS_LOCATION}"
        )
    elif post_text:
        alt_text = f"{post_text[:100]}... - {BUSINESS_NAME}"
    else:
        alt_text = (
            f"Professional handyman work by {BUSINESS_NAME} in {BUSINESS_LOCATION}"
        )

    # Create caption
    caption = f"{post_text[:150]}..." if len(post_text) > 150 else post_text

    # Create description
    description = f"""
{post_text}

Services: {", ".join(KEYWORDS[:5])}
Location: {BUSINESS_LOCATION}
Business: {BUSINESS_NAME}
Contact: 0274086199

Posted on Facebook: {image_data["post_date"]}
Engagement: {image_data["likes"]} likes, {image_data["shares"]} shares, {image_data["comments"]} comments
    """.strip()

    # Generate focus keyword
    focus_keyword = (
        "christchurch handyman" if "handyman" in post_text.lower() else KEYWORDS[0]
    )

    return {
        "title": title,
        "alt_text": alt_text,
        "caption": caption,
        "description": description,
        "focus_keyword": focus_keyword,
        "keywords": KEYWORDS,
    }


def download_image(url, filename):
    """Download image from URL"""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            with open(filename, "wb") as f:
                f.write(response.content)
            return True
    except Exception as e:
        print(f"Error downloading {url}: {e}")
    return False


def main():
    print("=" * 60)
    print("FACEBOOK IMAGE EXTRACTION & METADATA GENERATION")
    print("=" * 60)

    # Load posts data
    print("\n1. Loading scraped posts data...")
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        posts_data = json.load(f)
    print(f"   Loaded {len(posts_data)} posts")

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"   Output directory: {OUTPUT_DIR}")

    # Extract all images
    print("\n2. Extracting images from posts...")
    images = extract_images_from_posts(posts_data)
    print(f"   Found {len(images)} images across all posts")

    # Process each image
    print("\n3. Downloading images and generating metadata...")
    processed_images = []

    for idx, image_data in enumerate(images):
        # Generate filename
        post_id = image_data["post_id"]
        img_idx = image_data["image_index"]
        filename = f"{post_id}_{img_idx}.jpg"
        filepath = os.path.join(OUTPUT_DIR, filename)

        # Download image
        print(f"   [{idx + 1}/{len(images)}] Downloading: {filename}")
        success = download_image(image_data["image_url"], filepath)

        # Generate metadata
        seo_metadata = generate_seo_metadata(image_data)

        processed_image = {
            "filename": filename,
            "filepath": filepath,
            "downloaded": success,
            "post_id": post_id,
            "photo_id": image_data["photo_id"],
            "image_url": image_data["image_url"],
            "post_url": image_data["post_url"],
            "post_date": image_data["post_date"],
            "dimensions": {
                "width": image_data["width"],
                "height": image_data["height"],
            },
            "engagement": {
                "likes": image_data["likes"],
                "shares": image_data["shares"],
                "comments": image_data["comments"],
            },
            "wordpress_metadata": seo_metadata,
        }

        processed_images.append(processed_image)

    # Save metadata
    print(f"\n4. Saving metadata to {METADATA_FILE}...")
    metadata = {
        "extraction_date": datetime.now().isoformat(),
        "business_name": BUSINESS_NAME,
        "total_images": len(images),
        "successful_downloads": sum(1 for img in processed_images if img["downloaded"]),
        "images": processed_images,
    }

    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    # Print summary
    print("\n" + "=" * 60)
    print("EXTRACTION COMPLETE")
    print("=" * 60)
    print(f"Total images found: {len(images)}")
    print(
        f"Successfully downloaded: {sum(1 for img in processed_images if img['downloaded'])}"
    )
    print(
        f"Failed downloads: {sum(1 for img in processed_images if not img['downloaded'])}"
    )
    print(f"\nFiles saved:")
    print(f"  - Images: {OUTPUT_DIR}/")
    print(f"  - Metadata: {METADATA_FILE}")
    print("\nReady for WordPress upload!")


if __name__ == "__main__":
    main()
