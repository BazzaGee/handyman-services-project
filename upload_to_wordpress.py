#!/usr/bin/env python3
"""
Upload Facebook images to WordPress with SEO metadata
"""

import json
import os
import base64
import requests
from requests.auth import HTTPBasicAuth

# WordPress configuration
WP_URL = "http://localhost:8080"
WP_USER = "admin"
WP_PASS = "password"  # You may need to update this


def upload_image_to_wordpress(image_path, metadata):
    """Upload a single image to WordPress with metadata"""
    url = f"{WP_URL}/wp-json/wp/v2/media"

    # Prepare file
    filename = os.path.basename(image_path)

    with open(image_path, "rb") as img:
        files = {"file": (filename, img, "image/jpeg")}

        # Upload image
        response = requests.post(url, files=files, auth=HTTPBasicAuth(WP_USER, WP_PASS))

    if response.status_code == 201:
        media_data = response.json()
        media_id = media_data["id"]

        # Update metadata
        update_url = f"{WP_URL}/wp-json/wp/v2/media/{media_id}"
        update_data = {
            "title": metadata["title"][:100],
            "alt_text": metadata["alt_text"][:200],
            "caption": metadata["caption"][:300],
            "description": metadata["description"],
        }

        update_response = requests.post(
            update_url, json=update_data, auth=HTTPBasicAuth(WP_USER, WP_PASS)
        )

        return {
            "success": True,
            "media_id": media_id,
            "wordpress_url": media_data.get("source_url", ""),
            "filename": filename,
        }
    else:
        return {"success": False, "error": response.text, "filename": filename}


def main():
    print("=" * 60)
    print("WORDPRESS UPLOAD - FACEBOOK IMAGES")
    print("=" * 60)

    # Load metadata
    print("\n1. Loading image metadata...")
    with open("facebook-data-new/image_metadata.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    images = data["images"]
    total = len(images)
    print(f"   Found {total} images to upload")

    # Upload images
    print("\n2. Uploading to WordPress...")
    successful = []
    failed = []

    for idx, image_data in enumerate(images):
        filepath = image_data["filepath"]
        metadata = image_data["wordpress_metadata"]

        print(
            f"   [{idx + 1}/{total}] Uploading: {os.path.basename(filepath)}...",
            end=" ",
        )

        result = upload_image_to_wordpress(filepath, metadata)

        if result["success"]:
            print(f"OK (ID: {result['media_id']})")
            successful.append(result)
        else:
            print(f"FAIL")
            failed.append(result)

    # Save upload report
    print("\n3. Saving upload report...")
    report = {
        "upload_date": data["extraction_date"],
        "wordpress_url": WP_URL,
        "total_images": total,
        "successful_uploads": len(successful),
        "failed_uploads": len(failed),
        "successful": successful,
        "failed": failed,
    }

    with open("facebook-data-new/upload_report.json", "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Print summary
    print("\n" + "=" * 60)
    print("UPLOAD COMPLETE")
    print("=" * 60)
    print(f"Total images: {total}")
    print(f"Successfully uploaded: {len(successful)}")
    print(f"Failed uploads: {len(failed)}")
    print(f"\nWordPress Media Library: {WP_URL}/wp-admin/upload.php")
    print(f"Report saved: facebook-data-new/upload_report.json")


if __name__ == "__main__":
    main()
