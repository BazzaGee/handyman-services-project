#!/usr/bin/env python3
"""
Facebook Image Downloader for Master Multi-Tasker
Downloads all images from Facebook posts with comprehensive metadata.
"""

import json
import os
import re
import ssl
import urllib.request
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse
import time

# Configuration
BASE_DIR = Path(
    "C:/Users/barry/OneDrive/Desktop/Prospect List/Master Multi Tasker Christchurch Handyman Services.2"
)
IMAGES_DIR = BASE_DIR / "facebook-data-new" / "images"
DATA_DIR = BASE_DIR / "facebook-data-new" / "data"
BUSINESS_NAME = "Master Multi-Tasker - Christchurch Handyman Services"


def create_directories():
    """Create necessary directories."""
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✓ Created directories")
    print(f"  Images: {IMAGES_DIR}")
    print(f"  Data: {DATA_DIR}")


def format_date(iso_date):
    """Format ISO date to readable format."""
    if not iso_date:
        return ""
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d")
    except:
        return iso_date[:10] if iso_date else ""


def extract_all_images(post):
    """Extract all image URLs from a post."""
    images = []
    seen_urls = set()

    media_list = post.get("media", [])
    if not isinstance(media_list, list):
        return images

    for media in media_list:
        if not isinstance(media, dict):
            continue

        image_info = {
            "url": None,
            "width": 0,
            "height": 0,
            "id": media.get("id", ""),
            "ocrText": media.get("ocrText", ""),
            "thumbnail": media.get("thumbnail", ""),
        }

        # Try different image locations
        if "image" in media and isinstance(media["image"], dict):
            image_info["url"] = media["image"].get("uri", "")
            image_info["width"] = media["image"].get("width", 0)
            image_info["height"] = media["image"].get("height", 0)
        elif "photo_image" in media and isinstance(media["photo_image"], dict):
            image_info["url"] = media["photo_image"].get("uri", "")
            image_info["width"] = media["photo_image"].get("width", 0)
            image_info["height"] = media["photo_image"].get("height", 0)
        elif "thumbnail" in media and media["thumbnail"]:
            image_info["url"] = media["thumbnail"]

        if image_info["url"] and image_info["url"] not in seen_urls:
            seen_urls.add(image_info["url"])
            images.append(image_info)

    return images


def sanitize_filename(text):
    """Create a safe filename from text."""
    if not text:
        return ""
    # Remove special characters and replace spaces with underscores
    sanitized = re.sub(r"[^\w\s-]", "", text).strip().replace(" ", "_")
    # Limit length
    return sanitized[:40]


def generate_seo_data(post_text, post_date, ocr_text, image_index):
    """Generate SEO-friendly metadata."""
    # Extract service keywords
    service_keywords = []
    text_lower = (post_text or "").lower()

    service_map = {
        "deck": "Deck Staining",
        "shelf": "Shelving Installation",
        "shelves": "Shelving Installation",
        "door": "Door Repair",
        "paint": "Painting",
        "fence": "Fence Work",
        "garden": "Garden Maintenance",
        "assembly": "Kitset Assembly",
        "kitset": "Kitset Assembly",
        "bike": "Bike Assembly",
        "repair": "Home Repairs",
        "fix": "Home Repairs",
        "float": "Floating Shelves",
        "storage": "Storage Solutions",
        "flapper": "Plumbing",
        "brush": "Toilet Repair",
        "toilet": "Toilet Repair",
        "concrete": "Concrete Work",
        "stain": "Deck Staining",
        "oil": "Deck Oiling",
    }

    for keyword, service in service_map.items():
        if keyword in text_lower and service not in service_keywords:
            service_keywords.append(service)

    if not service_keywords:
        service_keywords.append("Handyman Services")

    service_str = " ".join(service_keywords[:2])

    # Generate title
    title = f"{service_str} Christchurch | Master Multi-Tasker | {post_date}"

    # Generate description
    description_parts = []
    if post_text:
        desc = post_text[:140].strip()
        if len(post_text) > 140:
            desc += "..."
        description_parts.append(desc)

    if (
        ocr_text
        and ocr_text != "No photo description available."
        and ocr_text != "May be an image of text"
    ):
        description_parts.append(f"Photo: {ocr_text}")

    description_parts.append(
        f"Professional handyman services in Christchurch by Master Multi-Tasker."
    )

    description = " ".join(description_parts)

    # Generate alt text
    if post_text:
        alt = f"Christchurch handyman work: {post_text[:100]}"
        if len(post_text) > 100:
            alt += "..."
    elif ocr_text and ocr_text not in [
        "No photo description available.",
        "May be an image of text",
        "May be an image of grass",
    ]:
        alt = f"Handyman project: {ocr_text}"
    else:
        alt = f"Professional handyman services in Christchurch - Master Multi-Tasker project showcase"

    # Generate tags
    tags = list(set(service_keywords))  # Remove duplicates
    tags.extend(["Christchurch", "Handyman", "Master Multi-Tasker"])

    return {
        "title": title,
        "description": description,
        "alt_text": alt,
        "tags": tags[:10],  # Limit to 10 tags
    }


def download_image_with_retry(url, filepath, max_retries=3):
    """Download image with retry logic."""
    # Create SSL context that ignores certificate verification
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "image/webp,image/apng,image/*,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.facebook.com/",
    }

    for attempt in range(max_retries):
        try:
            request = urllib.request.Request(url, headers=headers)

            with urllib.request.urlopen(
                request, timeout=30, context=ssl_context
            ) as response:
                if response.status == 200:
                    with open(filepath, "wb") as f:
                        f.write(response.read())
                    return True, None
                else:
                    return False, f"HTTP {response.status}"

        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)  # Wait before retry
                continue
            return False, str(e)

    return False, "Max retries exceeded"


def process_all_posts(data):
    """Process all posts and download images."""
    all_metadata = []
    stats = {
        "posts_processed": 0,
        "total_images": 0,
        "downloaded": 0,
        "skipped": 0,
        "failed": 0,
    }

    print(f"\nProcessing {len(data)} posts...\n")

    for post_idx, post in enumerate(data):
        post_id = post.get("postId", f"post_{post_idx}")
        post_text = post.get("text", "")
        post_date = format_date(post.get("time", ""))
        post_url = post.get("url", "")

        # Get engagement data
        likes = post.get("likes", 0) or post.get("reactionLikeCount", 0) or 0
        shares = post.get("shares", 0) or 0
        comments = post.get("comments", 0) or 0
        total_reactions = post.get("topReactionsCount", 0) or likes

        # Extract images
        images = extract_all_images(post)

        if not images:
            continue

        stats["posts_processed"] += 1
        stats["total_images"] += len(images)

        print(f"[{post_idx + 1}/{len(data)}] Post {post_id}: {len(images)} images")
        print(
            f"  Text: {post_text[:60]}..."
            if len(post_text) > 60
            else f"  Text: {post_text}"
        )

        for img_idx, img in enumerate(images):
            img_url = img["url"]
            if not img_url:
                continue

            # Create filename
            text_snippet = sanitize_filename(post_text[:25] if post_text else "")
            filename = f"{post_id}_img{img_idx + 1}_{text_snippet}.jpg"
            filepath = IMAGES_DIR / filename

            # Download or skip
            if filepath.exists():
                print(f"  [{img_idx + 1}/{len(images)}] ✓ Already exists: {filename}")
                stats["skipped"] += 1
            else:
                print(f"  [{img_idx + 1}/{len(images)}] Downloading...", end=" ")
                success, error = download_image_with_retry(img_url, filepath)

                if success:
                    print(f"✓ Saved as {filename}")
                    stats["downloaded"] += 1
                else:
                    print(f"✗ Failed: {error}")
                    stats["failed"] += 1
                    filepath = None

            # Generate SEO metadata
            seo_data = generate_seo_data(
                post_text, post_date, img.get("ocrText", ""), img_idx + 1
            )

            # Create metadata entry
            metadata = {
                "post_id": post_id,
                "image_index": img_idx + 1,
                "post_date": post_date,
                "post_text": post_text,
                "post_url": post_url,
                "image_url": img_url,
                "image_id": img.get("id", ""),
                "image_width": img.get("width", 0),
                "image_height": img.get("height", 0),
                "ocr_text": img.get("ocrText", ""),
                "thumbnail_url": img.get("thumbnail", ""),
                "local_filename": filename if filepath else None,
                "local_path": str(filepath) if filepath else None,
                "engagement": {
                    "likes": likes,
                    "shares": shares,
                    "comments": comments,
                    "total_reactions": total_reactions,
                },
                "seo_metadata": seo_data,
                "wordpress_data": {
                    "post_title": seo_data["title"],
                    "post_content": f"<p>{post_text}</p>" if post_text else "",
                    "post_excerpt": seo_data["description"][:200],
                    "featured_image": filename if filepath else None,
                    "tags": seo_data["tags"],
                    "meta_description": seo_data["description"][:160],
                    "image_alt_text": seo_data["alt_text"],
                },
            }

            all_metadata.append(metadata)

            # Small delay to be respectful
            time.sleep(0.1)

    return all_metadata, stats


def save_outputs(metadata_list, stats):
    """Save all output files."""
    print("\n" + "=" * 70)
    print("SAVING OUTPUT FILES")
    print("=" * 70)

    # 1. Full metadata JSON
    full_path = DATA_DIR / "complete_metadata.json"
    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "business": BUSINESS_NAME,
                "extraction_date": datetime.now().isoformat(),
                "statistics": stats,
                "images": metadata_list,
            },
            f,
            indent=2,
            ensure_ascii=False,
        )
    print(f"✓ Complete metadata: {full_path}")

    # 2. WordPress-ready JSON
    wordpress_data = [m["wordpress_data"] for m in metadata_list]
    wp_path = DATA_DIR / "wordpress_posts.json"
    with open(wp_path, "w", encoding="utf-8") as f:
        json.dump(wordpress_data, f, indent=2, ensure_ascii=False)
    print(f"✓ WordPress posts: {wp_path}")

    # 3. CSV for bulk import
    import csv

    csv_path = DATA_DIR / "wordpress_import.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Post Title",
                "Post Content",
                "Excerpt",
                "Featured Image",
                "Tags",
                "Meta Description",
                "Image Alt Text",
                "Post Date",
            ]
        )

        for m in metadata_list:
            wp = m["wordpress_data"]
            writer.writerow(
                [
                    wp["post_title"],
                    wp["post_content"],
                    wp["post_excerpt"],
                    wp["featured_image"] or "",
                    "|".join(wp["tags"]),
                    wp["meta_description"],
                    wp["image_alt_text"],
                    m["post_date"],
                ]
            )
    print(f"✓ CSV import file: {csv_path}")

    # 4. Image manifest
    manifest = {
        "business": BUSINESS_NAME,
        "total_images": len(metadata_list),
        "successful_downloads": stats["downloaded"] + stats["skipped"],
        "failed_downloads": stats["failed"],
        "images": [
            {
                "filename": m["local_filename"],
                "post_date": m["post_date"],
                "seo_title": m["seo_metadata"]["title"],
                "alt_text": m["seo_metadata"]["alt_text"],
                "tags": m["seo_metadata"]["tags"],
            }
            for m in metadata_list
            if m["local_filename"]
        ],
    }
    manifest_path = DATA_DIR / "image_manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"✓ Image manifest: {manifest_path}")


def main():
    """Main execution function."""
    print("=" * 70)
    print("FACEBOOK IMAGE DOWNLOADER")
    print(f"Business: {BUSINESS_NAME}")
    print("=" * 70)

    # Create directories
    create_directories()

    # Check for data file
    data_file = Path("facebook_posts.json")
    if not data_file.exists():
        print(f"\n✗ Data file not found: {data_file}")
        print("\nPlease save the Apify dataset to 'facebook_posts.json'")
        print("Dataset ID: A43DRhw9fVmwp6nNJ")
        return

    print(f"\n✓ Found data file: {data_file}")

    # Load data
    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    print(f"✓ Loaded {len(data)} posts")

    # Process posts
    metadata_list, stats = process_all_posts(data)

    # Save outputs
    if metadata_list:
        save_outputs(metadata_list, stats)

        # Print summary
        print("\n" + "=" * 70)
        print("PROCESSING COMPLETE")
        print("=" * 70)
        print(f"\nPosts with images: {stats['posts_processed']}")
        print(f"Total images found: {stats['total_images']}")
        print(f"Images downloaded: {stats['downloaded']}")
        print(f"Images skipped (already exist): {stats['skipped']}")
        print(f"Download failures: {stats['failed']}")
        print(f"\nOutput directory: {BASE_DIR / 'facebook-data-new'}")
        print(f"Images saved to: {IMAGES_DIR}")
        print(f"Metadata saved to: {DATA_DIR}")
    else:
        print("\n✗ No images found in the data")


if __name__ == "__main__":
    main()
