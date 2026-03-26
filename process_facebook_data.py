#!/usr/bin/env python3
"""
Facebook Image Extractor for Master Multi-Tasker
Extracts all images from Facebook posts and generates metadata for WordPress upload.
"""

import json
import os
import re
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime

# Configuration
BASE_DIR = Path(
    "C:/Users/barry/OneDrive/Desktop/Prospect List/Master Multi Tasker Christchurch Handyman Services.2"
)
IMAGES_DIR = BASE_DIR / "facebook-data-new" / "images"
DATA_DIR = BASE_DIR / "facebook-data-new" / "data"
BUSINESS_NAME = "Master Multi-Tasker - Christchurch Handyman Services"
BUSINESS_CONTEXT = "Professional handyman services in Christchurch, New Zealand. Services include kitset assembly, shelving installation, door repairs, painting, deck staining, and general home maintenance."


def sanitize_filename(text, max_length=50):
    """Create a safe filename from text."""
    if not text:
        return ""
    # Remove special characters and replace spaces with underscores
    sanitized = re.sub(r"[^\w\s-]", "", text).strip().replace(" ", "_")
    # Limit length
    return sanitized[:max_length]


def format_date(iso_date):
    """Format ISO date to readable format."""
    try:
        dt = datetime.fromisoformat(iso_date.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d")
    except:
        return iso_date


def extract_image_urls(post):
    """Extract all image URLs from a post's media."""
    images = []
    media_list = post.get("media", [])

    for media in media_list:
        if isinstance(media, dict):
            # Check for image object with uri
            if "image" in media and isinstance(media["image"], dict):
                uri = media["image"].get("uri")
                if uri and uri not in [img["url"] for img in images]:
                    images.append(
                        {
                            "url": uri,
                            "width": media["image"].get("width", 0),
                            "height": media["image"].get("height", 0),
                            "id": media.get("id", ""),
                            "ocrText": media.get("ocrText", ""),
                            "thumbnail": media.get("thumbnail", ""),
                        }
                    )
            # Check for thumbnail
            elif "thumbnail" in media and media["thumbnail"]:
                thumb = media["thumbnail"]
                if thumb not in [img["url"] for img in images] and "image" not in media:
                    images.append(
                        {
                            "url": thumb,
                            "width": 0,
                            "height": 0,
                            "id": media.get("id", ""),
                            "ocrText": media.get("ocrText", ""),
                            "thumbnail": thumb,
                        }
                    )
            # Check for photo_image
            elif "photo_image" in media and isinstance(media["photo_image"], dict):
                uri = media["photo_image"].get("uri")
                if uri and uri not in [img["url"] for img in images]:
                    images.append(
                        {
                            "url": uri,
                            "width": media["photo_image"].get("width", 0),
                            "height": media["photo_image"].get("height", 0),
                            "id": media.get("id", ""),
                            "ocrText": media.get("ocrText", ""),
                            "thumbnail": media.get("thumbnail", ""),
                        }
                    )

    return images


def generate_seo_title(post_text, post_date, image_index):
    """Generate SEO-friendly title."""
    # Extract key words from post
    keywords = []
    text_lower = post_text.lower() if post_text else ""

    if "deck" in text_lower:
        keywords.append("Deck")
    if "shelf" in text_lower or "shelves" in text_lower:
        keywords.append("Shelving")
    if "door" in text_lower:
        keywords.append("Door")
    if "paint" in text_lower:
        keywords.append("Painting")
    if "assembly" in text_lower or "kitset" in text_lower:
        keywords.append("Assembly")
    if "repair" in text_lower:
        keywords.append("Repair")
    if "fence" in text_lower:
        keywords.append("Fence")
    if "garden" in text_lower:
        keywords.append("Garden")

    if keywords:
        service = " ".join(keywords[:2])
    else:
        service = "Handyman Services"

    return f"{service} Christchurch - Master Multi-Tasker | {post_date}"


def generate_seo_description(post_text, ocr_text, business_context):
    """Generate SEO-friendly description."""
    # Combine post text and OCR
    description_parts = []

    if post_text:
        # Take first 150 chars of post
        desc = post_text[:150].strip()
        if len(post_text) > 150:
            desc += "..."
        description_parts.append(desc)

    if ocr_text and ocr_text != "No photo description available.":
        description_parts.append(f"Image shows: {ocr_text}")

    description_parts.append(f"Professional handyman services by {BUSINESS_NAME}.")

    return " ".join(description_parts)


def generate_alt_text(post_text, ocr_text, image_index):
    """Generate alt text for image."""
    if post_text:
        # Extract a concise description
        text = post_text[:120].strip()
        if len(post_text) > 120:
            text += "..."
        return f"Handyman work by Master Multi-Tasker Christchurch: {text}"
    elif ocr_text and ocr_text != "No photo description available.":
        return f"Handyman service image: {ocr_text}"
    else:
        return f"Professional handyman services by Master Multi-Tasker Christchurch - Image {image_index}"


def download_image(url, filepath):
    """Download image from URL to filepath."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        request = urllib.request.Request(url, headers=headers)

        with urllib.request.urlopen(request, timeout=30) as response:
            if response.status == 200:
                with open(filepath, "wb") as f:
                    f.write(response.read())
                return True
            else:
                print(f"  HTTP {response.status} for {url}")
                return False
    except Exception as e:
        print(f"  Error downloading {url}: {e}")
        return False


def process_posts(data):
    """Process all posts and extract images with metadata."""
    all_metadata = []
    download_count = 0
    skip_count = 0
    error_count = 0

    print(f"Processing {len(data)} posts...")

    for post_idx, post in enumerate(data):
        post_id = post.get("postId", f"post_{post_idx}")
        post_text = post.get("text", "")
        post_date = format_date(post.get("time", ""))
        post_url = post.get("url", "")
        likes = post.get("likes", 0)
        shares = post.get("shares", 0)
        comments = post.get("comments", 0)

        # Extract images from this post
        images = extract_image_urls(post)

        if images:
            print(
                f"\n[{post_idx + 1}/{len(data)}] Post {post_id}: Found {len(images)} images"
            )

            for img_idx, img in enumerate(images):
                img_url = img["url"]

                # Create unique filename
                safe_text = sanitize_filename(post_text[:30]) if post_text else "post"
                filename = f"{post_id}_{img_idx + 1}_{safe_text}.jpg"
                filepath = IMAGES_DIR / filename

                # Skip if already downloaded
                if filepath.exists():
                    print(f"  Image {img_idx + 1}: Already exists - {filename}")
                    skip_count += 1
                else:
                    # Download image
                    print(f"  Image {img_idx + 1}: Downloading {filename}")
                    if download_image(img_url, filepath):
                        print(f"    ✓ Downloaded successfully")
                        download_count += 1
                    else:
                        print(f"    ✗ Download failed")
                        error_count += 1

                # Generate metadata
                seo_title = generate_seo_title(post_text, post_date, img_idx + 1)
                seo_description = generate_seo_description(
                    post_text, img.get("ocrText", ""), BUSINESS_CONTEXT
                )
                alt_text = generate_alt_text(
                    post_text, img.get("ocrText", ""), img_idx + 1
                )

                # Create tags from post content
                tags = []
                text_lower = (post_text or "").lower()
                tag_map = {
                    "deck": "Deck Staining",
                    "shelf": "Shelving",
                    "shelves": "Shelving",
                    "door": "Door Repair",
                    "paint": "Painting",
                    "fence": "Fence Repair",
                    "garden": "Garden Work",
                    "assembly": "Kitset Assembly",
                    "bike": "Bike Assembly",
                    "kitset": "Kitset Assembly",
                    "repair": "Repairs",
                    "fix": "Repairs",
                    "chch": "Christchurch",
                    "christchurch": "Christchurch",
                    "handyman": "Handyman Services",
                }

                for keyword, tag in tag_map.items():
                    if keyword in text_lower and tag not in tags:
                        tags.append(tag)

                # Add default tags
                if "Handyman Services" not in tags:
                    tags.append("Handyman Services")
                if "Christchurch" not in tags:
                    tags.append("Christchurch")

                metadata = {
                    "post_id": post_id,
                    "post_url": post_url,
                    "post_date": post_date,
                    "post_text": post_text,
                    "image_index": img_idx + 1,
                    "image_id": img.get("id", ""),
                    "image_url": img_url,
                    "local_filename": filename,
                    "local_path": str(filepath),
                    "image_width": img.get("width", 0),
                    "image_height": img.get("height", 0),
                    "ocr_text": img.get("ocrText", ""),
                    "engagement": {
                        "likes": likes,
                        "shares": shares,
                        "comments": comments,
                    },
                    "seo_metadata": {
                        "title": seo_title,
                        "description": seo_description,
                        "alt_text": alt_text,
                        "tags": tags,
                    },
                    "wordpress_ready": {
                        "post_title": seo_title,
                        "post_content": f"<p>{post_text}</p>" if post_text else "",
                        "post_excerpt": seo_description[:200],
                        "featured_image": filename,
                        "tags": tags,
                        "meta_description": seo_description[:160],
                        "image_alt": alt_text,
                    },
                }

                all_metadata.append(metadata)

    return all_metadata, download_count, skip_count, error_count


def save_metadata(metadata_list):
    """Save metadata to JSON files."""
    # Save full metadata
    full_metadata_path = DATA_DIR / "all_images_metadata.json"
    with open(full_metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata_list, f, indent=2, ensure_ascii=False)

    print(f"\n✓ Full metadata saved to: {full_metadata_path}")

    # Save WordPress-ready metadata
    wordpress_metadata = [m["wordpress_ready"] for m in metadata_list]
    wordpress_path = DATA_DIR / "wordpress_upload_data.json"
    with open(wordpress_path, "w", encoding="utf-8") as f:
        json.dump(wordpress_metadata, f, indent=2, ensure_ascii=False)

    print(f"✓ WordPress upload data saved to: {wordpress_path}")

    # Save CSV for easy import
    import csv

    csv_path = DATA_DIR / "wordpress_upload_data.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "Title",
                "Content",
                "Excerpt",
                "Featured Image",
                "Tags",
                "Meta Description",
                "Alt Text",
            ]
        )

        for m in metadata_list:
            wp = m["wordpress_ready"]
            writer.writerow(
                [
                    wp["post_title"],
                    wp["post_content"],
                    wp["post_excerpt"],
                    wp["featured_image"],
                    "|".join(wp["tags"]),
                    wp["meta_description"],
                    wp["image_alt"],
                ]
            )

    print(f"✓ CSV data saved to: {csv_path}")


def main():
    """Main function to process Facebook data."""
    print("=" * 70)
    print(f"Facebook Image Extractor for {BUSINESS_NAME}")
    print("=" * 70)
    print(f"\nImages will be saved to: {IMAGES_DIR}")
    print(f"Metadata will be saved to: {DATA_DIR}\n")

    # Ensure directories exist
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Load the JSON data
    # Note: This script expects the data to be in a file called 'facebook_posts.json'
    # in the current directory. You can modify this to load from the dataset directly.

    # For now, let's create a sample showing the expected structure
    print("\n" + "=" * 70)
    print("USAGE INSTRUCTIONS:")
    print("=" * 70)
    print("\n1. Save your Apify dataset JSON to a file named 'facebook_posts.json'")
    print("   in the current directory.")
    print("\n2. Run this script to extract and download all images")
    print(
        "\n3. Images will be saved to the 'images' folder with metadata in 'data' folder"
    )

    # Check if data file exists
    data_file = Path("facebook_posts.json")
    if data_file.exists():
        print(f"\n✓ Found data file: {data_file}")
        with open(data_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        metadata_list, download_count, skip_count, error_count = process_posts(data)

        if metadata_list:
            save_metadata(metadata_list)

            print("\n" + "=" * 70)
            print("PROCESSING COMPLETE")
            print("=" * 70)
            print(f"Total posts processed: {len(data)}")
            print(f"Total images found: {len(metadata_list)}")
            print(f"Images downloaded: {download_count}")
            print(f"Images skipped (already exist): {skip_count}")
            print(f"Download errors: {error_count}")
            print(f"\nAll files saved to: {BASE_DIR / 'facebook-data-new'}")
        else:
            print("\n✗ No images found in the data")
    else:
        print(f"\n✗ Data file not found: {data_file}")
        print("\nTo use this script:")
        print("1. Get the full dataset from Apify (dataset ID: A43DRhw9fVmwp6nNJ)")
        print("2. Save it as 'facebook_posts.json' in the current directory")
        print("3. Run this script again")


if __name__ == "__main__":
    main()
